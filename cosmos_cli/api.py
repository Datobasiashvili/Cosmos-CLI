import requests

class CosmosClient:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.headers = {"Authorization": f"Bearer {token}"}

    def _request(self, method: str, path: str, **kwargs) -> dict:
        response = requests.request(
            method, f"{self.base_url}{path}", headers=self.headers, **kwargs
        )
        self._raise_for_status_with_details(response)
        return response.json()

    @staticmethod
    def _raise_for_status_with_details(response: requests.Response) -> None:
        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError as e:
            try:
                body = response.json()
            except ValueError:
                body = response.text
            raise requests.exceptions.HTTPError(
                f"{e} | response body: {body}", response=response
            ) from e

    # Courses
    def get_courses(self) -> list[dict]:
        return self._request("GET", "/api/courses")["courses"]

    def get_archived_courses(self) -> list[dict]:
        return self._request("GET", "/api/courses/archived")["courses"]

    def add_course(self, title: str, color: str = "") -> dict:
        return self._request(
            "POST", "/api/courses", json={"title": title, "color": color}
        )

    def archive_course(self, course_id: str) -> dict:
        return self._request("PATCH", f"/api/courses/{course_id}/archive")

    def delete_course(self, course_id: str) -> dict:
        return self._request("DELETE", f"/api/courses/{course_id}")

    # Sessions
    def start_session(self, course_id: str, description: str = "") -> dict:
        return self._request(
            "POST",
            f"/api/courses/{course_id}/sessions",
            json={"description": description},
        )

    def complete_session(self, course_id: str, session_id: str, duration) -> dict:
        return self._request(
            "PATCH",
            f"/api/courses/{course_id}/sessions/{session_id}",
            json={"duration": duration},
        )

    def delete_session(self, course_id: str, session_id: str) -> dict:
        return self._request(
            "DELETE", f"/api/courses/{course_id}/sessions/{session_id}"
        )
        
    # Progress
    def get_weekly_progress(self, course_id, week, tz="UTC"):
        return self._request(
            "GET", f"/api/courses/{course_id}/stats/weekly",
            params={"week": week, "tz": tz}
        )
        
        

    # Friends
    def get_friends(self) -> list[dict]:
        return self._request("GET", "/api/friends")

    def get_friends_status(self):
        return self._request("GET", "/api/friends/status")
