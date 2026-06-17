from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Default pagination that also lets clients request a larger page.

    Used by the frontend's dropdowns, which fetch full option lists with
    `?page_size=1000`. Capped to avoid unbounded queries.
    """

    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 1000
