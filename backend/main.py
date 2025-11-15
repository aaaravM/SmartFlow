# backend/main.py

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import json

from .config import settings
from .database import init_db, get_db
from .database.models import User
from .api import auth, settings as settings_api, transforms
from .services.websocket_service import manager
from .api.auth import get_current_user

# Create FastAPI app
app = FastAPI(
    title="SmartFlow API",
    description="AI-Powered Clipboard Intelligence",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(settings_api.router)
app.include_router(transforms.router)

# Serve static files (website)
# app.mount("/static", StaticFiles(directory="../website"), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    print("\n" + "="*60)
    print("🚀 SMARTFLOW API STARTING")
    print("="*60 + "\n")
    
    init_db()
    print(f"✓ Environment: {settings.ENVIRONMENT}")
    print(f"✓ Debug: {settings.DEBUG}")
    print(f"✓ API running on: http://{settings.API_HOST}:{settings.API_PORT}")
    print()

@app.get("/")
async def root():
    return {
        "message": "SmartFlow API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": str(datetime.now())}

@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time communication"""
    
    # Accept connection first
    await websocket.accept()
    
    try:
        # Wait for auth message
        auth_message = await websocket.receive_text()
        auth_data = json.loads(auth_message)
        
        token = auth_data.get('token')
        if not token:
            await websocket.send_text(json.dumps({"type": "error", "message": "No token provided"}))
            await websocket.close()
            return
        
        # Validate token (simplified - should use get_current_user)
        from jose import jwt, JWTError
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            email = payload.get("sub")
            
            user = db.query(User).filter(User.email == email).first()
            if not user:
                await websocket.send_text(json.dumps({"type": "error", "message": "Invalid token"}))
                await websocket.close()
                return
            
            # Connect
            await manager.connect(websocket, user.id)
            
            # Send init message
            await manager.send_personal_message({
                "type": "init",
                "message": "Connected successfully",
                "user_id": user.id
            }, websocket)
            
            # Listen for messages
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                msg_type = message.get('type')
                
                if msg_type == 'ping':
                    await manager.send_personal_message({"type": "pong"}, websocket)
                
                elif msg_type == 'analyze':
                    # Handle analyze request
                    await manager.send_personal_message({
                        "type": "analysis",
                        "data": message.get('data')
                    }, websocket)
        
        except JWTError:
            await websocket.send_text(json.dumps({"type": "error", "message": "Invalid token"}))
            await websocket.close()
            return
        
    except WebSocketDisconnect:
        if 'user' in locals():
            manager.disconnect(websocket, user.id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        if 'user' in locals():
            manager.disconnect(websocket, user.id)

if __name__ == "__main__":
    import uvicorn
    from datetime import datetime
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )