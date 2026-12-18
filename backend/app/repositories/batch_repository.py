from backend.app.core.exceptions import RepositoryError
from backend.app.providers.database.connection import SupabaseDataApi


class BatchRepository:
    def __init__(self, data_api: SupabaseDataApi, user_id: str) -> None:
        self._data_api = data_api
        self._user_id = user_id

    def create_job(self, total_rows: int) -> str:
        rows = self._data_api.request(
            "POST",
            "batch_jobs",
            payload={"user_id": self._user_id, "total_rows": total_rows, "status": "processing"},
        )
        if not rows or not isinstance(rows[0].get("id"), str):
            raise RepositoryError("Database did not return the batch job.")
        return rows[0]["id"]

    def create_item(
        self,
        *,
        batch_id: str,
        row_number: int,
        status: str,
        prospect_id: str | None = None,
        email_id: str | None = None,
        error_code: str | None = None,
    ) -> None:
        self._data_api.request(
            "POST",
            "batch_job_items",
            payload={
                "batch_job_id": batch_id,
                "row_number": row_number,
                "status": status,
                "prospect_id": prospect_id,
                "generated_email_id": email_id,
                "error_code": error_code,
            },
        )

    def finish_job(self, batch_id: str, succeeded: int, failed: int) -> None:
        rows = self._data_api.request(
            "PATCH",
            "batch_jobs",
            params={
                "id": f"eq.{batch_id}",
                "user_id": f"eq.{self._user_id}",
            },
            payload={
                "status": "completed" if failed == 0 else "completed_with_errors",
                "succeeded": succeeded,
                "failed": failed,
            },
        )
        if not rows:
            raise RepositoryError("Batch job status could not be updated.")

    def get_job(self, batch_id: str) -> dict[str, object] | None:
        rows = self._data_api.request(
            "GET",
            "batch_jobs",
            params={
                "select": "*",
                "user_id": f"eq.{self._user_id}",
                "id": f"eq.{batch_id}",
                "limit": "1",
            },
        )
        return rows[0] if rows else None

    def list_items(self, batch_id: str) -> list[dict[str, object]]:
        return self._data_api.request(
            "GET",
            "batch_job_items",
            params={
                "select": "*",
                "batch_job_id": f"eq.{batch_id}",
                "order": "row_number.asc",
            },
        )

    def get_emails(self, email_ids: list[str]) -> list[dict[str, object]]:
        if not email_ids:
            return []
        values = ",".join(email_ids)
        return self._data_api.request(
            "GET",
            "generated_emails",
            params={
                "select": "id,subject,body,follow_up,provider,model",
                "id": f"in.({values})",
                "user_id": f"eq.{self._user_id}",
            },
        )
