BIZPILOT AI FRONTEND SOURCE

Copy this package's index.html, vite.config.js and src folder into your existing frontend directory.
Back up your current src first. Keep your existing package.json and node_modules.

Required packages already expected in your project:
react, react-dom, vite, @vitejs/plugin-react, lucide-react, recharts

Create frontend/.env.local containing:
VITE_API_URL=http://127.0.0.1:8000

Run backend, then from frontend run: npm run dev

Backend endpoints expected:
POST /auth/signup JSON {full_name,email,password}
POST /auth/login (OAuth2 form username/password, with JSON email/password fallback)
GET /users/me with Bearer token
POST /documents/upload multipart field file
POST /documents/{document_id}/process
GET /invoices/
PATCH /invoices/{invoice_id}/review JSON {review_status}

Upload response must contain document_id, id, or document.id. If it differs, adjust DocumentUpload.jsx.
The revenue chart is sample trend data; invoice totals and counts use live API data.
Do not place Gemini keys or Supabase service-role keys in frontend files.
