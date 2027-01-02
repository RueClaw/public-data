#!/usr/bin/env python3
"""Optional local MCP stdio transport. Expose only the four offline research tools."""
from contextlib import closing
import json
import sys

from library import web
from library_agent import AgentService
from research import DEFAULT_BYTES, MAX_BYTES, MIN_BYTES, OPERATIONS, TRUST, serialized

VERSIONS = ('2025-11-25', '2025-06-18', '2025-03-26')
MAX_LINE = 65536


def tool(name):
    properties = {'query': {'type': 'string', 'maxLength': 512}}
    if name == 'context':
        properties['budget'] = {'type': 'integer', 'minimum': MIN_BYTES, 'maximum': MAX_BYTES,
                                'default': DEFAULT_BYTES, 'description': 'UTF-8 bytes in the JSON brief'}
    schema = {'type': 'object', 'properties': properties, 'additionalProperties': False}
    if name in ('context', 'compare'):
        schema['required'] = ['query']
    return {'name': name, 'description': OPERATIONS[name] + ' ' + TRUST,
            'inputSchema': schema, 'annotations': {'readOnlyHint': True, 'openWorldHint': False}}


def error(request_id, code, message):
    return {'jsonrpc': '2.0', 'id': request_id, 'error': {'code': code, 'message': message}}


class Session:
    def __init__(self, service):
        self.service = service
        self.state = 'new'

    def respond(self, request):
        if (not isinstance(request, dict) or request.get('jsonrpc') != '2.0'
                or not isinstance(request.get('method'), str)):
            return error(None, -32600, 'Invalid request')
        method, params = request['method'], request.get('params', {})
        if 'id' not in request:
            if method == 'notifications/initialized' and self.state == 'negotiated':
                self.state = 'ready'
            return None
        ident = request['id']
        if type(ident) not in (str, int):
            return error(None, -32600, 'Invalid request ID')
        if not isinstance(params, dict):
            return error(ident, -32602, 'Expected named parameters')
        if method == 'ping':
            result = {}
        elif method == 'initialize' and self.state == 'new':
            version = params.get('protocolVersion')
            if not isinstance(version, str):
                return error(ident, -32602, 'Missing protocolVersion')
            self.state = 'negotiated'
            result = {'protocolVersion': version if version in VERSIONS else VERSIONS[0],
                      'capabilities': {'tools': {}}, 'serverInfo': {'name': 'public-data', 'version': '1.0'},
                      'instructions': TRUST}
        elif self.state != 'ready':
            return error(ident, -32002, 'Initialize the session first')
        elif method == 'tools/list':
            result = {'tools': [tool(name) for name in OPERATIONS]}
        elif method == 'tools/call':
            name, args = params.get('name'), params.get('arguments', {})
            if not isinstance(name, str) or name not in OPERATIONS:
                return error(ident, -32602, 'Unknown research tool')
            if not isinstance(args, dict) or 'action' in args:
                return error(ident, -32602, 'Invalid tool arguments')
            try:
                data = self.service.run({'action': name, **args})
                result = {'content': [{'type': 'text', 'text': serialized(data)}], 'isError': False}
            except (OSError, ValueError) as exc:
                message = str(exc) if isinstance(exc, ValueError) else 'Library unavailable'
                result = {'content': [{'type': 'text', 'text': message}], 'isError': True}
        else:
            return error(ident, -32601, 'Method not found')
        return {'jsonrpc': '2.0', 'id': ident, 'result': result}


def serve(session, source, output):
    while line := source.readline(MAX_LINE + 1):
        if len(line) > MAX_LINE:
            while line and not line.endswith(b'\n'):
                line = source.readline(MAX_LINE + 1)
            response = error(None, -32600, 'Request too large')
        else:
            try:
                response = session.respond(json.loads(line.decode('utf-8')))
            except (ValueError, RecursionError):
                response = error(None, -32700, 'Parse error')
        if response:
            output.write(json.dumps(response, separators=(',', ':')).encode() + b'\n')
            output.flush()


if __name__ == '__main__':
    with closing(AgentService(web.ROOT, web.catalog)) as service:
        serve(Session(service), sys.stdin.buffer, sys.stdout.buffer)
