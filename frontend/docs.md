MoneyMate Frontend - Complete
The frontend is running at http://localhost:3000 and the production build is ready in frontend/dist/.
Tech Stack
React 19 + Vite 7 (fast dev/build)
Bootstrap 5 + React-Bootstrap (responsive UI)
React Router v7 (client-side routing)
Axios (API client with interceptors)
React Dropzone (drag-and-drop PDF upload)
React Markdown (AI chat response rendering)
React Hot Toast (notifications)
Project Structure
frontend/├── src/│   ├── components/│   │   ├── auth/ProtectedRoute.jsx     # Auth guard for routes│   │   └── layout/│   │       ├── Navbar.jsx              # Responsive nav with user dropdown│   │       ├── Footer.jsx              # Site footer│   │       └── Layout.jsx              # Outlet wrapper│   ├── context/AuthContext.jsx          # Global auth state management│   ├── services/api.js                 # Axios instance + all API endpoints│   ├── pages/│   │   ├── Landing.jsx                 # Hero, features, how-it-works, CTA│   │   ├── Login.jsx                   # Google OAuth sign-in│   │   ├── AuthCallback.jsx            # OAuth redirect handler│   │   ├── Dashboard.jsx               # Stats, quick actions, activity│   │   ├── Upload.jsx                  # Drag-and-drop PDF upload│   │   ├── Chat.jsx                    # AI financial assistant chat│   │   ├── Profile.jsx                 # Account management + security│   │   └── NotFound.jsx                # 404 page│   ├── styles/index.css                # Custom design system (CSS vars)│   ├── App.jsx                         # Routes + providers│   └── main.jsx                        # Entry point├── .env                                # API base URL config└── vite.config.js                      # Dev proxy + code splitting
Pages Built
Page	Route	Features
Landing	/	Animated hero, feature cards, steps, CTA
Login	/login	Google OAuth button, redirect protection
Dashboard	/dashboard	Stat cards, quick actions, activity feed
Upload	/upload	Drag-and-drop zone, progress bar, results
AI Chat	/chat	Real-time chat, suggested prompts, markdown rendering
Profile	/profile	Edit name, security options, account deletion
404	*	Gradient styled error page
Production-Ready Features
JWT token refresh with Axios interceptors (automatic)
Protected routes with auth guard
Code splitting (vendor, bootstrap, utils chunks)
Responsive design (mobile-first)
Custom CSS design system with variables
Google Fonts (Inter + Space Grotesk)
Toast notifications for all actions
Running
cd frontendnpm run dev      # Dev server on port 3000npm run build    # Production build to dist/npm run preview  # Preview production build


Google Console config         .env config                    What happens
─────────────────────         ───────────────                ────────────
GOOGLE_REDIRECT_URI           http://127.0.0.1:8000         Google → Backend callback ✅
  → matches Console URI 1       /auth/google/callback

FRONTEND_URL (FIXED)          http://localhost:3000          Backend → Frontend callback ✅
                                /auth/callback?tokens...