Frontend Run Instructions

1. Install dependencies

```bash
cd frontend
npm install
```

2. Start dev server

```bash
npm start
```

3. Open in browser

- Visit http://localhost:3000

Notes
- The React preview expects the backend at http://localhost:8000 (same host). If you run backend on another host/port, configure a proxy or update fetch URL in `App.jsx`.
- For production build, run `npm run build` and serve the `dist` folder with a static server.
