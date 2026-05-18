import uvicorn

if __name__ == '__main__':
    # Import app from backend.main
    try:
        from backend.main import app
    except Exception:
        # fallback when running from backend folder
        from main import app
    print('Starting uvicorn programmatically...')
    import sys
    sys.stdout.flush()
    try:
        uvicorn.run(app, host='127.0.0.1', port=8000, log_level='info')
    except Exception as e:
        print('uvicorn.run failed:', e)
        import traceback; traceback.print_exc()
        sys.stdout.flush()
