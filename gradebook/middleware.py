from django.db import connection


class IframeCookieMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        origin = request.META.get('HTTP_ORIGIN', '')
        referer = request.META.get('HTTP_REFERER', '')
        is_https = request.is_secure() or origin.startswith('https://') or referer.startswith('https://')
        if is_https:
            for cookie in response.cookies.values():
                cookie['samesite'] = 'None'
                cookie['secure'] = True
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
