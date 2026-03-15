from schemas.task_graph import TaskCategory
from db.postgres_client import PostgresClient

class CoverageAnalyzer:
    def __init__(self):
        self.pg = PostgresClient()

    def get_coverage_report(self):
        report = {}
        for category in TaskCategory:
            report[category.value] = {
                "count": 0,
                "percentage": 0.0,
                "tasks": [],
                "status": "No data"
            }

        try:
            conn = self.pg._get_conn()
            cur = conn.cursor()

            cur.execute("SELECT category, COUNT(*) as count, array_agg(DISTINCT task) as tasks FROM episodes GROUP BY category")
            rows = cur.fetchall()

            total_episodes = sum([row['count'] for row in rows])

            for row in rows:
                cat = row['category']
                if cat in report:
                    report[cat]['count'] = row['count']
                    report[cat]['tasks'] = row['tasks']
                    report[cat]['percentage'] = (row['count'] / total_episodes) * 100 if total_episodes > 0 else 0.0

                    if row['count'] == 0:
                        report[cat]['status'] = "Critical Gap"
                    elif row['count'] < 10:
                        report[cat]['status'] = "Needs Collection"
                    else:
                        report[cat]['status'] = "Healthy"

            cur.close()
            conn.close()
        except Exception as e:
            print(f"Warning: Coverage query failed. {e}")

        return report
