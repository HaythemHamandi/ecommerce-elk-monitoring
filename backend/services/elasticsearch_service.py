
from elasticsearch import Elasticsearch, NotFoundError
from config import ELASTICSEARCH_URL

es = Elasticsearch(ELASTICSEARCH_URL)


def get_logs(page=1, size=10, level=None, service=None):
    filters = []

    if level:
        filters.append({"term": {"level.keyword": level}})

    if service:
        filters.append({"term": {"service.keyword": service}})

    response = es.search(
        index="ecommerce-*",
        from_=(page - 1) * size,
        size=size,
        query={"bool": {"filter": filters}}
    )

    return {
        "total": response["hits"]["total"]["value"],
        "page": page,
        "size": size,
        "logs": [
            {"id": hit["_id"], **hit["_source"]}
            for hit in response["hits"]["hits"]
        ]
    }


def get_log_by_id(log_id):
    response = es.search(
        index="ecommerce-*",
        size=1,
        query={"ids": {"values": [log_id]}}
    )

    hits = response["hits"]["hits"]

    if not hits:
        return None

    hit = hits[0]
    return {"id": hit["_id"], **hit["_source"]}


def search_logs(q=None, level=None, service=None, page=1, size=10):
    filters = []

    if level:
        filters.append({"term": {"level.keyword": level}})

    if service:
        filters.append({"term": {"service.keyword": service}})

    query = {"bool": {"filter": filters}}

    if q:
        query["bool"]["must"] = [
            {"query_string": {"query": q, "default_operator": "AND"}}
        ]

    response = es.search(
        index="ecommerce-*",
        from_=(page - 1) * size,
        size=size,
        query=query
    )

    return {
        "total": response["hits"]["total"]["value"],
        "page": page,
        "size": size,
        "results": [
            {"id": hit["_id"], **hit["_source"]}
            for hit in response["hits"]["hits"]
        ]
    }


def get_stats():
    response = es.search(
        index="ecommerce-*",
        size=0,
        aggs={
            "by_level": {
                "terms": {"field": "level.keyword", "size": 20}
            },
            "by_service": {
                "terms": {"field": "service.keyword", "size": 20}
            }
        }
    )

    return {
        "total_logs": response["hits"]["total"]["value"],
        "by_level": [
            {"level": item["key"], "count": item["doc_count"]}
            for item in response["aggregations"]["by_level"]["buckets"]
        ],
        "by_service": [
            {"service": item["key"], "count": item["doc_count"]}
            for item in response["aggregations"]["by_service"]["buckets"]
        ]
    }
