
from flask_restx import Namespace, Resource
from services.elasticsearch_service import get_stats
from services.mongodb_service import get_uploaded_files

stats_ns = Namespace("Statistics", description="Statistiques des logs")
files_ns = Namespace("Files", description="Fichiers importés")


@stats_ns.route("")
class Statistics(Resource):

    @stats_ns.doc("get_statistics")
    def get(self):
        return get_stats(), 200


@files_ns.route("")
class FilesList(Resource):

    @files_ns.doc("get_uploaded_files")
    def get(self):
        files = get_uploaded_files()
        return {
            "total": len(files),
            "files": files
        }, 200
