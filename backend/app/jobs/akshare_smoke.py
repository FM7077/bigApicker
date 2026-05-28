from app.services.data_provider.akshare_provider import AkShareProvider


def main() -> None:
    provider = AkShareProvider()
    stock_list = provider.get_stock_list()
    realtime = provider.get_realtime_quotes()
    print(
        {
            "stock_list_count": len(stock_list),
            "realtime_count": len(realtime),
            "stock_sample": stock_list[:2],
        }
    )


if __name__ == "__main__":
    main()
