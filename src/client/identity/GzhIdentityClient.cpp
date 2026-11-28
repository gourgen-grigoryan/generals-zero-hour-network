#include "GzhIdentityClient.hpp"
#include <curl/curl.h>
#include <json-c/json.h>
#include <memory>
#include <stdexcept>
#include <limits>
#include <utility>

namespace {
using Json = std::unique_ptr<json_object, decltype(&json_object_put)>;
using Curl = std::unique_ptr<CURL, decltype(&curl_easy_cleanup)>;
using Headers = std::unique_ptr<curl_slist, decltype(&curl_slist_free_all)>;
Json object() {
    Json j(json_object_new_object(), json_object_put);
    if (!j) throw std::runtime_error("GZH JSON allocation failed");
    return j;
}
void put(json_object* j, const char* k, const std::string& s) {
    if (s.size()>4096) throw std::runtime_error("GZH input too long");
    auto* v=json_object_new_string_len(s.data(), static_cast<int>(s.size()));
    if (!v) throw std::runtime_error("GZH JSON allocation failed");
    if (json_object_object_add(j,k,v)!=0) { json_object_put(v); throw std::runtime_error("GZH JSON error"); }
}
json_object* field(json_object* j,const char* k,json_type type) {
    json_object* v=nullptr;
    if (!json_object_object_get_ex(j,k,&v) || !json_object_is_type(v,type))
        throw std::runtime_error("GZH response contract mismatch");
    return v;
}
std::string str(json_object* j,const char* k) {
    auto* v=field(j,k,json_type_string);
    return {json_object_get_string(v),static_cast<size_t>(json_object_get_string_len(v))};
}
size_t receive(char* data,size_t n,size_t m,void* ctx) noexcept {
    auto& s=*static_cast<std::string*>(ctx);
    if (m && n>65536/m) return 0;
    auto bytes=n*m;
    if (bytes>65536-s.size()) return 0;
    try { s.append(data,bytes); } catch (...) { return 0; }
    return bytes;
}
void init_curl() {
    static const auto rc=curl_global_init(CURL_GLOBAL_DEFAULT);
    if (rc!=CURLE_OK) throw std::runtime_error("GZH HTTP initialization failed");
}
Json request(const char* path,json_object* body,const std::string& token,int expected) {
    init_curl();
    Curl h(curl_easy_init(),curl_easy_cleanup);
    if (!h) throw std::runtime_error("GZH HTTP initialization failed");
    Headers headers(nullptr,curl_slist_free_all);
    auto add=[&](const char* v) {
        auto* next=curl_slist_append(headers.get(),v);
        if (!next) throw std::runtime_error("GZH HTTP allocation failed");
        headers.release(); headers.reset(next);
    };
    add("Content-Type: application/json");
    if (!token.empty()) add(("Authorization: Bearer "+token).c_str());
    std::string response, url=std::string("http://127.0.0.1:18096")+path;
    auto set=[&](CURLoption opt,auto value){if(curl_easy_setopt(h.get(),opt,value)!=CURLE_OK) throw std::runtime_error("GZH HTTP configuration failed");};
    set(CURLOPT_URL,url.c_str()); set(CURLOPT_PROXY,""); set(CURLOPT_FOLLOWLOCATION,0L);
    set(CURLOPT_CONNECTTIMEOUT_MS,3000L); set(CURLOPT_TIMEOUT_MS,15000L); set(CURLOPT_NOSIGNAL,1L);
    set(CURLOPT_HTTPHEADER,headers.get()); set(CURLOPT_WRITEFUNCTION,receive); set(CURLOPT_WRITEDATA,&response);
    if (body) { set(CURLOPT_POST,1L); set(CURLOPT_POSTFIELDS,json_object_to_json_string_ext(body,JSON_C_TO_STRING_PLAIN)); }
    if(curl_easy_perform(h.get())!=CURLE_OK) throw std::runtime_error("GZH Identity API unavailable");
    long code=0; curl_easy_getinfo(h.get(),CURLINFO_RESPONSE_CODE,&code);
    if(code!=expected) throw std::runtime_error("GZH Identity API HTTP status "+std::to_string(code));
    auto* parser=json_tokener_new();
    if (!parser) throw std::runtime_error("GZH JSON allocation failed");
    json_tokener_set_flags(parser,JSON_TOKENER_STRICT);
    Json j(json_tokener_parse_ex(parser,response.data(),static_cast<int>(response.size())),json_object_put);
    auto err=json_tokener_get_error(parser); json_tokener_free(parser);
    if (!j || err!=json_tokener_success || !json_object_is_type(j.get(),json_type_object)) throw std::runtime_error("GZH invalid response");
    return j;
}
gzh::PlayerIdentity parse_profile(json_object* j) {
    auto id=json_object_get_int64(field(j,"native_profile_id",json_type_int));
    if(id<=0 || id>std::numeric_limits<std::int32_t>::max()) throw std::runtime_error("GZH invalid profile identifier");
    return {str(j,"player_id"),str(j,"nickname"),static_cast<std::int32_t>(id)};
}
}
namespace gzh {
PlayerIdentity IdentityClient::register_account(const std::string& email,const std::string& nickname,const std::string& password) {
    auto j=object(); put(j.get(),"email",email); put(j.get(),"nickname",nickname); put(j.get(),"password",password);
    return parse_profile(request("/v1/accounts",j.get(),{},201).get());
}
PlayerIdentity IdentityClient::login(const std::string& email,const std::string& password) {
    if(!token_.empty()) throw std::runtime_error("GZH session already active; log out first");
    auto j=object(); put(j.get(),"email",email); put(j.get(),"password",password);
    auto r=request("/v1/sessions",j.get(),{},200);
    auto player=parse_profile(r.get()); auto token=str(r.get(),"access_token");
    if(token.size()!=43 || token.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")!=std::string::npos) throw std::runtime_error("GZH invalid session response");
    token_=std::move(token); return player;
}
PlayerIdentity IdentityClient::profile() const {
    if(token_.empty()) throw std::runtime_error("GZH login required");
    return parse_profile(request("/v1/me",nullptr,token_,200).get());
}
void IdentityClient::logout() {
    if(token_.empty()) return;
    auto j=object(); auto r=request("/v1/logout",j.get(),token_,200);
    if(!json_object_get_boolean(field(r.get(),"revoked",json_type_boolean))) throw std::runtime_error("GZH session not revoked");
    token_.clear();
}
}
