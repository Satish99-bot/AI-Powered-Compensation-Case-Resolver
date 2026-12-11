from app.api import app

print("\nREGISTERED FASTAPI ROUTES")
print("=" * 50)

for route in app.routes:
    print(
        type(route).__name__,
        getattr(route, "path", ""),
        getattr(route, "methods", None)
    )

print("=" * 50)