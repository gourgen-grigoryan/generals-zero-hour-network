#pragma once
#include <cstdint>
#include <string>

namespace gzh {
struct PlayerIdentity {
    std::string player_id;
    std::string nickname;
    std::int32_t native_profile_id{};
};
// First-party GZH development API only. Explicit GZH credentials only.
// Calls are synchronous; use an application-owned worker thread, never a UI thread.
class IdentityClient {
public:
    IdentityClient() = default;
    IdentityClient(const IdentityClient&) = delete;
    IdentityClient& operator=(const IdentityClient&) = delete;
    PlayerIdentity register_account(const std::string& email, const std::string& nickname, const std::string& password);
    PlayerIdentity login(const std::string& email, const std::string& password);
    PlayerIdentity profile() const;
    void logout();
private:
    std::string token_;
};
}
