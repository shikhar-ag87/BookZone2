# BookZone Frontend

React + TypeScript + Vite frontend for the BookZone Library Management System.

## Features

-   **Glassmorphism Dark Theme**: Modern UI with glassmorphic design elements
-   **Authentication**: Supabase Auth integration with email/password
-   **Role-Based Access**: Different views for Admin, Librarian, and Member roles
-   **Book Catalog**: Browse, search, and filter books
-   **Fuzzy Search**: Intelligent search with relevance ranking
-   **Member Dashboard**: View active loans, fines, reservations, and recommendations
-   **Librarian Dashboard**: Manage checkouts, returns, and inventory
-   **Admin Dashboard**: System administration and user management
-   **Responsive Design**: Mobile-friendly layouts

## Tech Stack

-   **React 18**: UI library
-   **TypeScript**: Type safety
-   **Vite**: Build tool and dev server
-   **React Router**: Client-side routing
-   **Supabase JS**: Authentication and database client
-   **CSS3**: Styling with CSS custom properties

## Getting Started

### Prerequisites

-   Node.js 18+ and npm/yarn/pnpm
-   Supabase project with URL and anon key

### Installation

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Create `.env` file:

```bash
cp .env.example .env
```

3. Configure environment variables in `.env`:

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

### Development

Start the development server:

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

### Build

Build for production:

```bash
npm run build
```

The build output will be in the `dist/` directory.

### Preview Production Build

Preview the production build locally:

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── components/       # Reusable components
│   │   ├── Navbar.tsx    # Navigation bar
│   │   └── ProtectedRoute.tsx  # Route guard
│   ├── contexts/         # React contexts
│   │   └── AuthContext.tsx     # Authentication context
│   ├── pages/           # Page components
│   │   ├── Home.tsx     # Landing page
│   │   ├── Login.tsx    # Login page
│   │   ├── Register.tsx # Registration page
│   │   ├── Catalog.tsx  # Book catalog
│   │   ├── BookDetail.tsx    # Book details
│   │   ├── Search.tsx   # Search page
│   │   ├── MemberDashboard.tsx    # Member dashboard
│   │   ├── LibrarianDashboard.tsx # Librarian dashboard
│   │   └── AdminDashboard.tsx     # Admin dashboard
│   ├── services/        # API clients
│   │   ├── api.ts       # Backend API client
│   │   └── supabase.ts  # Supabase client
│   ├── styles/          # Global styles
│   │   └── global.css   # Global CSS variables and utilities
│   ├── types/           # TypeScript types
│   │   └── index.ts     # Type definitions
│   ├── App.tsx          # Root component with routing
│   ├── main.tsx         # Entry point
│   └── vite-env.d.ts    # Vite environment types
├── index.html           # HTML template
├── package.json         # Dependencies
├── tsconfig.json        # TypeScript config
├── vite.config.ts       # Vite config
└── .env.example         # Environment template
```

## Environment Variables

| Variable                 | Description              | Required |
| ------------------------ | ------------------------ | -------- |
| `VITE_API_URL`           | Backend API base URL     | Yes      |
| `VITE_SUPABASE_URL`      | Supabase project URL     | Yes      |
| `VITE_SUPABASE_ANON_KEY` | Supabase anon/public key | Yes      |

## Available Routes

### Public Routes

-   `/` - Home/Landing page
-   `/catalog` - Browse book catalog
-   `/search` - Search books
-   `/books/:id` - Book details
-   `/login` - User login
-   `/register` - User registration

### Protected Routes (Members)

-   `/dashboard` - Member dashboard

### Protected Routes (Librarian/Admin)

-   `/manage` - Librarian dashboard

### Protected Routes (Admin Only)

-   `/admin` - Admin dashboard

## Demo Credentials

After seeding the database, use these credentials to test different roles:

**Admin:**

-   Email: admin@bookzone.edu
-   Password: Admin@123

**Librarian:**

-   Email: librarian@bookzone.edu
-   Password: Librarian@123

**Member:**

-   Email: member@bookzone.edu
-   Password: Member@123

## Styling

The application uses a custom glassmorphism dark theme with CSS custom properties defined in `src/styles/global.css`.

### Color Palette

-   Primary: #6366f1 (Indigo)
-   Secondary: #8b5cf6 (Purple)
-   Accent: #ec4899 (Pink)
-   Success: #10b981 (Green)
-   Warning: #f59e0b (Amber)
-   Danger: #ef4444 (Red)

### Key CSS Classes

-   `.glass` - Glassmorphism container
-   `.card` - Card container
-   `.btn` - Button styles (variants: primary, secondary, danger)
-   `.badge` - Badge styles (variants: primary, success, warning, danger)
-   `.input` - Input field styles
-   `.alert` - Alert messages (variants: success, error, warning, info)

## API Integration

The frontend communicates with the backend API through the `api` service in `src/services/api.ts`. All API calls automatically include the JWT token from localStorage when authenticated.

## Authentication Flow

1. User registers via `/register` - Creates Supabase auth account + DB user record
2. User logs in via `/login` - Authenticates with Supabase, receives JWT
3. JWT stored in localStorage and included in API requests
4. `AuthContext` manages user state and authentication operations
5. `ProtectedRoute` component guards routes requiring authentication

## Development Tips

-   Use React DevTools for debugging component state
-   Check browser console for API errors
-   Network tab shows API requests and responses
-   Hot module replacement (HMR) enabled for fast development
-   TypeScript errors shown in editor and terminal

## Troubleshooting

**CORS Errors:**

-   Ensure backend has correct CORS origins configured
-   Check that API_URL environment variable is correct

**Authentication Issues:**

-   Verify Supabase URL and anon key are correct
-   Check that backend is running and accessible
-   Clear localStorage and try logging in again

**Build Errors:**

-   Run `npm install` to ensure all dependencies are installed
-   Check TypeScript errors with `npm run lint`
-   Ensure all environment variables are set

**Styling Issues:**

-   Check that global.css is imported in main.tsx
-   Verify CSS custom properties are defined
-   Use browser DevTools to inspect styles

## Browser Support

-   Chrome/Edge (latest 2 versions)
-   Firefox (latest 2 versions)
-   Safari (latest 2 versions)

## Performance

-   Code splitting with React Router
-   Lazy loading for routes
-   Optimized images and assets
-   Minimal bundle size with Vite
-   Production build uses minification and tree-shaking

## Contributing

1. Follow the existing code style
2. Use TypeScript for type safety
3. Add comments for complex logic
4. Test changes in multiple browsers
5. Ensure responsive design works on mobile

## License

This project is for educational purposes as part of a DBMS course.
