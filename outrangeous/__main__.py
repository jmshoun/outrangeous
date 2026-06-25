import uvicorn


def main() -> None:
    uvicorn.run(
        "outrangeous.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        access_log=True,
    )


if __name__ == "__main__":
    main()
