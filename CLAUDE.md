# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Django + Vue.js** enterprise management system implementing Role-Based Access Control (RBAC). The project follows a modular monolith architecture with a RESTful API backend and a Vue 3 frontend.

**Tech Stack:**
- Backend: Django 5.2, Django REST Framework, GraphQL (graphene-django), MySQL 8.0
- Frontend: Vue 3.2, Element Plus, Vuex, Vue Router
- Authentication: JWT via djangorestframework-simplejwt
- AI Integration: LangChain + Alibaba Qwen (通义千问)

## Common Commands

### Backend (Django)
```bash
cd backend

# Run development server
python manage.py runserver 127.0.0.1:8000

# Database migrations
python manage.py makemigrations
python manage.py migrate

# Run tests (pytest)
pytest                               # All tests
pytest -m unit                      # Unit tests only
pytest -m integration               # Integration tests only
pytest -m smoke                     # Smoke tests (core features)
pytest user/tests/                  # Tests in specific directory
pytest -v                           # Verbose output

# Create superuser
python manage.py createsuperuser
```

### Frontend (Vue.js)
```bash
cd frontend

# Install dependencies (use npm registry mirror)
npm config set registry https://registry.npmmirror.com
npm install

# Run development server
npm run serve

# Build for production
npm run build
```

### Python Dependencies
```bash
# Use Tsinghua mirror for faster installs
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

### Quick Start Scripts
```bash
# Start both Django and Vue services
./scripts/start_project.sh

# Run full test suite with reports
./scripts/run_tests.sh
```

## Architecture

### Django Apps Structure

The backend is organized into 7 core apps:

| App | Purpose | Key Models |
|-----|---------|------------|
| `user` | User management | `SysUser`, `SysUserRole` |
| `role` | Role/permission management | `SysRole`, `SysRoleMenu` |
| `menu` | Dynamic menu system | `SysMenu` |
| `bsns` | Business organization | `SysDept`, `SysPost` |
| `intelligence` | AI intelligence features | `AppLeaderboard`, `SweBenchLeaderboard` |
| `llm` | LLM chatbot | `LlmConversation`, `LlmMessage` |
| `price_scout` | Quotation management | `PricingCache`, `Quotation` |

### API Routing

All backend APIs are prefixed with app names in `mysite/urls.py`:
- `/user/` - User management
- `/role/` - Role management
- `/menu/` - Menu and permissions
- `/intelligence/` - Intelligence data
- `/llm/` - Chatbot APIs
- `/bsns/` - Department/position management
- `/price-scout/` - Quotation management
- `/graphql` - GraphQL endpoint (GraphiQL enabled)

### Frontend API Proxy

The Vue dev server proxies backend requests via `vue.config.js`:
- `/api/*` → `http://127.0.0.1:8000/*`
- `/graphql` → `http://127.0.0.1:8000/graphql`

### Authentication Flow

1. Login via `/user/login/` returns JWT access/refresh tokens
2. `JwtAuthenticationMiddleware` (in `user/middleware.py`) validates tokens on each request
3. User roles determine menu visibility and API access

The RBAC model: `User ← (many-to-many) → Role ← (many-to-many) → Menu`

## Coding Standards

### Naming Conventions
- Python: `snake_case` for functions/variables, `PascalCase` for classes
- JavaScript: `camelCase` for functions/variables, `PascalCase` for components
- API routes: kebab-case, e.g., `/hot-apps`, `/user-center`

### Database Operations
- **Always use Django ORM** - never raw SQL strings
- If raw SQL is required, use parameterized queries only
- All database credentials must come from `.env` (use `python-decouple`'s `config()`)

### API Response Format
```json
{
    "code": 200,
    "msg": "操作成功",
    "data": { ... }
}
```

Status codes: 200 (success), 400 (bad request), 401 (unauthorized), 403 (forbidden), 500 (server error)

### Vue Component Structure
```vue
<template>
  <!-- Template -->
</template>

<script>
export default {
  name: 'ComponentName',
  components: {},
  props: {},
  data() {},
  computed: {},
  watch: {},
  created() {},
  mounted() {},
  methods: {}
}
</script>

<style scoped>
/* Scoped styles only */
</style>
```

### Git Commit Format
```
<type>(<scope>): <subject>

Types: feat, fix, docs, style, refactor, test, chore
Example: feat(user): add avatar upload functionality
```

## Configuration

### Environment Variables (.env)
Required variables (see `backend/.env.example`):
- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode (True/False)
- `QWEN_API_KEY` - Alibaba Qwen API key for AI features
- `DB_PASSWORD` - MySQL password (if different from hardcoded)

### Database
Default database: `unicom` on `localhost:3306`
Default credentials: `root` / `123456` (update `.env` in production)

### Default Admin Account
- Username: `admin`
- Password: `123456`

## Testing

Test configuration in `backend/pytest.ini`:
- Reports output to `backend/reports/`
- Coverage reports: HTML in `reports/coverage/`, terminal output
- Test markers: `@pytest.mark.unit`, `@pytest.mark.integration`, `@pytest.mark.smoke`, `@pytest.mark.slow`
- `--reuse-db` flag enabled for faster test runs

## Key Files Reference

| File | Purpose |
|------|---------|
| `backend/mysite/settings.py` | Django configuration |
| `backend/mysite/urls.py` | URL routing |
| `backend/mysite/schema.py` | GraphQL schema |
| `frontend/vue.config.js` | Vue CLI config with proxy |
| `frontend/src/router/index.js` | Vue Router configuration |
| `frontend/src/store/` | Vuex state management |
| `.qoder/rules/gen-rules.md` | Detailed coding standards (Chinese) |
