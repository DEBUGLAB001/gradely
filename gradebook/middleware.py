from http.cookies import Morsel

from django.db import connection

Morsel._reserved.setdefault('partitioned', 'Partitioned')
Morsel._flags.add('partitioned')


class IframeCookieMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        host = request.get_host().split(':')[0].lower()
        if request.is_secure() or host.endswith('.debuglab.online'):
            for cookie in response.cookies.values():
                cookie['samesite'] = 'None'
                cookie['secure'] = True
                cookie['partitioned'] = True
        return response


class _QueryCounter:
    def __init__(self):
        self.count = 0

    def __call__(self, execute, sql, params, many, context):
        self.count += 1
        return execute(sql, params, many, context)


class QueryCountMiddleware:
    PLACEHOLDER = b'__DB_QUERY_COUNT__'

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        counter = _QueryCounter()
        request.db_query_counter = counter
        with connection.execute_wrapper(counter):
            response = self.get_response(request)

        content_type = response.get('Content-Type', '')
        if (
            not getattr(response, 'streaming', False)
            and 'text/html' in content_type
            and self.PLACEHOLDER in response.content
        ):
            response.content = response.content.replace(
                self.PLACEHOLDER,
                str(counter.count).encode('utf-8'),
            )
            if response.has_header('Content-Length'):
                response['Content-Length'] = str(len(response.content))

        return response
