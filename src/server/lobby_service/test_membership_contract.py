"""Isolated tests of actual service.py handler/dispatch; fake DB and identity only.
No network sockets, PostgreSQL connection, account creation, or service launch.
Run as: python test_membership_contract.py PATH/TO/service.py
"""
import contextlib
import importlib.util
import io
import json
import pathlib
import sys
import types
import unittest
import urllib.error
from unittest.mock import patch, Mock

P = '7f000000-0000-4000-8000-000000000001'
Q = '7f000000-0000-4000-8000-000000000002'
R = '7f000000-0000-4000-8000-000000000003'
T = 'A' * 43
U = 'B' * 43
PATH = '/v1/rooms/membership'

class DBError(Exception):
    pass

# Only dependencies are replaced. actor(), Handler.handle_api(), dispatch(),
# membership() and their production error handling are loaded unmodified.
def load_service(path):
    modules = {'psycopg2': types.SimpleNamespace(Error=DBError),
               'matchmaking': types.SimpleNamespace(maintain=Mock()),
               'lifecycle': types.SimpleNamespace(),
               'unified_lifecycle': types.SimpleNamespace(maintain=Mock(), PATHS=())}
    spec = importlib.util.spec_from_file_location('gzh_membership_candidate', path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module

class Cursor:
    def __init__(self, members, trace):
        self.members, self.trace = members, trace
        self.row = None
    def execute(self, sql, params):
        self.trace.append(('query', sql, params))
        if sql != 'SELECT room_id::text FROM lobby.room_members WHERE player_id=%s':
            raise AssertionError('Unexpected SQL in membership route: '+sql)
        value = self.members.get(params[0])
        self.row = (value,) if value is not None else None
    def fetchone(self):
        return self.row

class Contract(unittest.TestCase):
    def setUp(self):
        self.members, self.trace = {Q:R}, []
        self.cur = Cursor(self.members, self.trace)
        @contextlib.contextmanager
        def transaction():
            self.trace.append(('begin',))
            try:
                yield self.cur
            finally:
                self.trace.append(('end',))
        def identity(req, timeout):
            self.trace.append(('identity', req.full_url, timeout))
            token = req.get_header('Authorization')
            if token not in ('Bearer '+T, 'Bearer '+U):
                raise urllib.error.HTTPError(req.full_url,401,'revoked',{},None)
            return io.BytesIO(json.dumps({'player_id':P if token.endswith(T) else Q}).encode())
        for target, replacement in [('transaction',transaction),('maintain',lambda cur,pid:self.trace.append(('maintain',pid))),('OPENER',types.SimpleNamespace(open=identity))]:
            p = patch.object(SERVICE,target,replacement)
            p.start(); self.addCleanup(p.stop)
        for module in (SERVICE.matchmaking,SERVICE.unified_lifecycle):
            module.maintain.reset_mock()
    def request(self, token=T, path=PATH, method='GET'):
        handler = object.__new__(SERVICE.Handler)
        handler.command, handler.path = method,path
        handler.headers = {} if token is None else {'Authorization':'Bearer '+token}
        handler.wfile = io.BytesIO()
        handler.send_response = Mock()
        handler.send_header = Mock()
        handler.end_headers = Mock()
        handler.handle_api()
        return handler.send_response.call_args.args[0], json.loads(handler.wfile.getvalue()), dict(c.args for c in handler.send_header.call_args_list)
    def assert_response(self, expected, token=T, **kw):
        status,body,headers=self.request(token,**kw)
        self.assertEqual((status,body),expected)
        self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertEqual(headers['Content-Type'],'application/json')
    def test_absence(self):
        self.assert_response((200,{'room_id':None}))
    def test_membership(self):
        self.assert_response((200,{'room_id':R}),U)
    def test_actor_isolation(self):
        self.assert_response((200,{'room_id':None}),T)
        self.assert_response((200,{'room_id':R}),U)
        self.assertEqual([x[2] for x in self.trace if x[0]=='query'],[(P,),(Q,)])
    def test_no_auth(self):
        self.assert_response((401,{'error':'invalid_session'}),None)
        self.assertEqual(self.trace,[])
    def test_malformed_token(self):
        self.assert_response((401,{'error':'invalid_session'}),'bad')
        self.assertEqual(self.trace,[])
    def test_revoked(self):
        self.assert_response((401,{'error':'invalid_session'}),'C'*43)
        self.assertFalse(any(x[0]=='begin' for x in self.trace))
    def test_identity_unavailable(self):
        with patch.object(SERVICE.OPENER,'open',side_effect=OSError('offline')):
            self.assert_response((503,{'error':'identity_unavailable'}))
        self.assertEqual(self.trace,[])
    def test_db_unavailable(self):
        with patch.object(self.cur,'execute',side_effect=DBError('offline')):
            self.assert_response((503,{'error':'database_unavailable'}))
    def test_unexpected_error(self):
        with patch.object(self.cur,'execute',side_effect=RuntimeError('unexpected')):
            self.assert_response((500,{'error':'internal_error'}))
    def test_maintenance_order(self):
        self.assert_response((200,{'room_id':None}))
        self.assertEqual([x[0] for x in self.trace],['identity','begin','maintain','query','end'])
        SERVICE.matchmaking.maintain.assert_called_once_with(self.cur)
        SERVICE.unified_lifecycle.maintain.assert_called_once_with(self.cur)
    def test_expired_membership_reaped_before_query(self):
        def reap(cur,pid):
            self.members.pop(pid,None)
        with patch.object(SERVICE,'maintain',reap):
            self.assert_response((200,{'room_id':None}),U)
    def test_repeated_query_does_not_mutate_membership(self):
        before=dict(self.members)
        with patch.object(SERVICE,'event') as event:
            for _ in range(3):
                self.assert_response((200,{'room_id':R}),U)
            event.assert_not_called()
        self.assertEqual(before,self.members)
    def test_client_supplied_actor_query_rejected(self):
        self.assert_response((404,{'error':'not_found'}),path=PATH+'?player_id='+Q)
        self.assertFalse(any(x[0]=='query' for x in self.trace))
    def test_post_not_supported(self):
        with patch.object(SERVICE.Handler,'body',return_value={'player_id':Q}):
            self.assert_response((404,{'error':'not_found'}),method='POST')
        self.assertFalse(any(x[0]=='query' for x in self.trace))

if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit(__doc__)
    SERVICE=load_service(pathlib.Path(sys.argv.pop()).resolve())
    unittest.main(verbosity=2)
