import requests
import streamlit as st

API_BASE = "http://127.0.0.1:8000"
REQUEST_TIMEOUT = 15


def api_request(method: str, path: str, **kwargs):
    url = f"{API_BASE}{path}"
    try:
        return requests.request(method, url, timeout=REQUEST_TIMEOUT, **kwargs)
    except requests.RequestException as exc:
        st.error(f"API request failed: {exc}")
        return None


st.set_page_config(page_title="Notes ML App", layout="centered")
st.title("Smart Notes Classifier")

action = st.selectbox(
    "Choose an action",
    ["Add Note", "View All Notes", "View Note by ID", "Update Note", "Delete Note"],
)

if action == "Add Note":
    st.header("Add Note")
    title = st.text_input("Title")
    content = st.text_area("Content")

    if st.button("Save & Classify"):
        if not title or not content:
            st.warning("Please enter title and content")
        else:
            response = api_request("POST", "/notes", json={"title": title, "content": content})
            if response is None:
                st.stop()
            if response.status_code in (200, 201):
                data = response.json()
                st.success("Note saved successfully")
                st.write(f"Category: {data.get('category', 'N/A')}")
                st.write(f"Confidence: {data.get('confidence_score', 'N/A')}")
            else:
                st.error(f"Failed to save note ({response.status_code})")

if action == "View All Notes":
    st.header("Saved Notes")
    if st.button("Load Notes"):
        response = api_request("GET", "/notes")
        if response is None:
            st.stop()
        if response.status_code == 200:
            notes = response.json()
            if not notes:
                st.info("No notes found")
            else:
                for note in notes:
                    with st.expander(f"#{note['id']} - {note['title']}"):
                        st.write(note["content"])
                        st.write(f"Category: {note.get('category', 'N/A')}")
                        st.write(f"Confidence: {note.get('confidence_score', 'N/A')}")
        else:
            st.error(f"Could not fetch notes ({response.status_code})")

if action == "View Note by ID":
    st.header("View Note by ID")
    note_id = st.number_input("Note ID", min_value=1, step=1)
    if st.button("Get Note"):
        response = api_request("GET", f"/notes/{int(note_id)}")
        if response is None:
            st.stop()
        if response.status_code == 200:
            note = response.json()
            st.subheader(note["title"])
            st.write(note["content"])
            st.write(f"Category: {note.get('category', 'N/A')}")
            st.write(f"Confidence: {note.get('confidence_score', 'N/A')}")
        elif response.status_code == 404:
            st.warning("Note not found")
        else:
            st.error(f"Request failed ({response.status_code})")

if action == "Update Note":
    st.header("Update Note")
    note_id = st.number_input("Note ID to update", min_value=1, step=1)
    new_title = st.text_input("New title (optional)")
    new_content = st.text_area("New content (optional)")

    if st.button("Update Note"):
        payload = {}
        if new_title.strip():
            payload["title"] = new_title
        if new_content.strip():
            payload["content"] = new_content

        if not payload:
            st.warning("Enter at least one value to update")
        else:
            response = api_request("PUT", f"/notes/{int(note_id)}", json=payload)
            if response is None:
                st.stop()
            if response.status_code == 200:
                updated = response.json()
                st.success("Note updated successfully")
                st.write(f"Title: {updated['title']}")
                st.write(f"Category: {updated.get('category', 'N/A')}")
                st.write(f"Confidence: {updated.get('confidence_score', 'N/A')}")
            elif response.status_code == 404:
                st.warning("Note not found")
            else:
                st.error(f"Update failed ({response.status_code})")

if action == "Delete Note":
    st.header("Delete Note")
    note_id = st.number_input("Note ID to delete", min_value=1, step=1)
    if st.button("Delete Note"):
        response = api_request("DELETE", f"/notes/{int(note_id)}")
        if response is None:
            st.stop()
        if response.status_code == 200:
            data = response.json()
            st.success(data.get("message", "Note deleted"))
        elif response.status_code == 404:
            st.warning("Note not found")
        else:
            st.error(f"Delete failed ({response.status_code})")
