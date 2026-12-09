from fastapi import FastAPI

app = FastAPI(title="Starkiller Mod", version="1.0.0")

@app.get("/")
def root():
    return {"status": "ok", "app": "Starkiller Mod - Empire jalan!"}

@app.get("/health")
def health():
    return {"status": "healthy"}
