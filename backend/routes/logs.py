
from flask_restx import Namespace, Resource, reqparse

from services.elasticsearch_service import (
    get_logs,
    get_log_by_id,
    search_logs
)

# Namespace Logs
ns = Namespace(
    "Logs",
    description="Recherche et consultation des logs"
)

parser = reqparse.RequestParser()
parser.add_argument("page", type=int, default=1)
parser.add_argument("size", type=int, default=10)
parser.add_argument("level", type=str)
parser.add_argument("service", type=str)


@ns.route("")
class LogsList(Resource):

    @ns.doc("get_logs")
    @ns.expect(parser)
    def get(self):
        args = parser.parse_args()

        if args["page"] < 1 or not 1 <= args["size"] <= 100:
            return {"error": "page >= 1 et size entre 1 et 100"}, 400

        return get_logs(
            page=args["page"],
            size=args["size"],
            level=args["level"],
            service=args["service"]
        ), 200


@ns.route("/<string:log_id>")
class LogDetail(Resource):

    @ns.doc("get_log_by_id")
    def get(self, log_id):
        log = get_log_by_id(log_id)

        if log is None:
            return {"error": "Log introuvable"}, 404

        return log, 200


# Namespace Search
search_ns = Namespace(
    "Search",
    description="Recherche avancée des logs"
)

search_parser = reqparse.RequestParser()
search_parser.add_argument("q", type=str)
search_parser.add_argument("level", type=str)
search_parser.add_argument("service", type=str)
search_parser.add_argument("page", type=int, default=1)
search_parser.add_argument("size", type=int, default=10)


@search_ns.route("")
class LogSearch(Resource):

    @search_ns.doc("search_logs")
    @search_ns.expect(search_parser)
    def get(self):
        args = search_parser.parse_args()

        if args["page"] < 1 or not 1 <= args["size"] <= 100:
            return {"error": "page >= 1 et size entre 1 et 100"}, 400

        return search_logs(
            q=args["q"],
            level=args["level"],
            service=args["service"],
            page=args["page"],
            size=args["size"]
        ), 200
