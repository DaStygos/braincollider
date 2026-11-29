from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class ProblemChapterPrerequisiteMigrationTests(TransactionTestCase):
    """Keep legacy Problem-to-Problem prerequisite tables intact during upgrade."""

    migrate_from = ("problems", "0021_problem_is_archived")
    migrate_to = ("problems", "0022_problem_prerequisites")

    def test_migration_coexists_with_legacy_problem_prerequisite_table(self):
        executor = MigrationExecutor(connection)
        leaf_nodes = executor.loader.graph.leaf_nodes()
        targets = [node for node in leaf_nodes if node[0] != "problems"]
        targets.append(self.migrate_from)
        executor.migrate(targets)

        historical_apps = executor.loader.project_state(targets).apps
        HistoricalProblem = historical_apps.get_model("problems", "Problem")
        problem = HistoricalProblem.objects.create(
            title="Problème historique",
            statement="Énoncé",
            solution="Correction",
        )

        with connection.cursor() as cursor:
            cursor.execute(
                'CREATE TABLE "problems_problem_prerequisites" ('
                '"id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, '
                '"from_problem_id" bigint NOT NULL REFERENCES "problems_problem" ("id"), '
                '"to_problem_id" bigint NOT NULL REFERENCES "problems_problem" ("id"))'
            )
            cursor.execute(
                "INSERT INTO problems_problem_prerequisites (from_problem_id, to_problem_id) VALUES (%s, %s)",
                [problem.pk, problem.pk],
            )

        try:
            MigrationExecutor(connection).migrate(leaf_nodes)
            tables = set(connection.introspection.table_names())
            self.assertIn("problems_problem_prerequisites", tables)
            self.assertIn("problems_problem_chapter_prerequisites", tables)
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM problems_problem_prerequisites")
                self.assertEqual(cursor.fetchone()[0], 1)
                cursor.execute("PRAGMA foreign_key_list(problems_problem_chapter_prerequisites)")
                self.assertIn("training_chapter", {row[2] for row in cursor.fetchall()})
        finally:
            # Restore the test database even when the legacy-table collision is reproduced.
            if "problems_problem_prerequisites" in connection.introspection.table_names():
                with connection.cursor() as cursor:
                    cursor.execute("DROP TABLE problems_problem_prerequisites")
            MigrationExecutor(connection).migrate(leaf_nodes)
