
# Frontend (Next.js)

## Prerequisites
- Node.js 18+

## Setup & Run
```powershell
cd frontend
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

The frontend expects the backend at [http://localhost:8000](http://localhost:8000) by default.

## Flow of Execution
1. **PDF Upload**
	- User selects a PDF and uploads via the UI.
	- Frontend sends a POST request to `/ingest` on the backend.
	- Shows upload status and ingestion result.
2. **Chat / Query**
	- User enters a question in the chat box.
	- Frontend sends a POST request to `/query` on the backend with the question.
	- Displays the answer and source info returned from backend.

## Features
- Simple UI for PDF upload and chat.
- Status messages for upload and query.
- Responsive layout (basic CSS, easy to extend).

## Troubleshooting
- If you see CORS errors, ensure the backend allows requests from `localhost:3000`.
- If the backend is not running, chat and upload will fail.

## Customization
- You can style the UI by editing `styles.css` or add components in `pages/index.js`.
- To change backend URL, update API endpoints in the frontend code.
