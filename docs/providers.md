# Additional Data Providers

Existing provider interfaces:

- `AkShareProvider`
- `BaoStockProvider`
- `TushareProvider`

Next providers can implement `MarketDataProvider`:

- JoinQuant / JQData
- EastMoney direct adapter
- Tushare Pro full implementation
- Commercial data providers such as Wind, Choice, iFinD

Provider implementations should normalize fields before storage and never leak source-specific field names into frontend APIs.
