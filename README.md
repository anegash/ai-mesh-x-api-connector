# X API Connector

X/Twitter API microservice connector for AI Mesh platform.

## Quick Start

```bash
# Install dependencies
poetry install

# Run development server
make dev

# Run tests
make test
```

## Deployment

```bash
# Deploy to production
./deploy/deploy.sh production your-server-ip
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

## API Endpoints

- `POST /tweets` - Create tweets
- `GET /tweets/{id}` - Get specific tweet
- `POST /users/lookup` - User lookup
- `GET /users/{id}` - Get user by ID
- `POST /search/tweets` - Search tweets

## Security

Uses per-request credential handling - no user credentials stored on server.
Only `MESH_BEARER_SECRET` is stored for AI Mesh authentication.