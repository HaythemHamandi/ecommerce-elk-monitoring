
from flask import Flask
from flask_restx import Api, Resource
from routes.upload import upload_ns
from routes.logs import ns as logs_ns, search_ns
from routes.monitoring import stats_ns, files_ns

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

api = Api(
    app,
    version="1.0",
    title="E-Commerce ELK Monitoring API",
    description="API REST pour la recherche et la gestion des logs e-commerce",
    doc="/swagger"
)


@api.route("/api/v1/health")
class Health(Resource):

    def get(self):
        return {
            "status": "success",
            "message": "Backend Flask opérationnel",
            "version": "1.0"
        }, 200


api.add_namespace(logs_ns, path="/api/v1/logs")
api.add_namespace(search_ns, path="/api/v1/search")
api.add_namespace(stats_ns, path="/api/v1/stats")
api.add_namespace(files_ns, path="/api/v1/files")
api.add_namespace(upload_ns, path="/api/v1/upload")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
