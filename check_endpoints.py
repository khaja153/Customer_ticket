from fastapi.routing import APIRoute
from main import app

print("\nRegistered API Endpoints:")
print("=" * 35)
for route in app.routes:
    if isinstance(route, APIRoute):
        methods = ", ".join(route.methods)
        print(f"{methods:<15} {route.path}")
