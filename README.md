# GT-ML-kNN Trading Bot

A cryptocurrency trading bot that implements a k-Nearest Neighbors (kNN) machine learning strategy for automated trading on Binance Futures.

## Features

- **kNN Machine Learning Strategy**: Uses historical data patterns to predict market movements
- **Automated Trading**: Executes trades based on TradingView signals via webhook
- **Risk Management**: Built-in stop-loss and take-profit orders
- **Real-time Execution**: Processes signals immediately through Flask webhook
- **Binance Futures Support**: Compatible with Binance Futures testnet and mainnet

## Architecture

### Components

1. **Flask Webhook Server** (`app.py`)
   - Receives trading signals from TradingView
   - Processes JSON data with symbol, command, and quantity
   - Executes trades via Binance API

2. **Binance Trading Engine** (`binance.py`)
   - Handles all Binance Futures API interactions
   - Manages order placement, position sizing, and risk management
   - Supports market orders with automatic SL/TP

3. **Configuration** (`globals.py`)
   - API credentials and trading parameters
   - Stop-loss percentage and take-profit multiplier settings

### Trading Strategy

The bot uses a k-Nearest Neighbors algorithm implemented in Pine Script:

- **Feature Engineering**: RSI, CCI, ROC, and Volume indicators
- **Historical Analysis**: Finds similar market conditions from past data
- **Signal Generation**: Classifies current market state for buy/sell decisions
- **Risk Management**: 10% stop-loss with 3x take-profit distance

## Setup

### Prerequisites

- Python 3.8+
- Binance Futures account
- TradingView account with webhook access

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd TradingBot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure API credentials:
   - Edit `globals.py` and add your Binance API key and secret
   - For testnet: Use Binance testnet credentials
   - For mainnet: Use Binance mainnet credentials

4. Set up environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your configuration
```

### Configuration

#### API Credentials
Edit `globals.py`:
```python
apiKey = "your_binance_api_key"
apiSecret = "your_binance_api_secret"
```

#### Trading Parameters
```python
stopLossProzentage = 10  # 10% stop-loss
tpMulti = 3              # 3x take-profit distance
```

### Deployment

1. **Local Development**:
```bash
python app.py
```

2. **Production Deployment**:
   - Deploy to a server with public IP
   - Use a process manager like PM2 or systemd
   - Set up SSL for secure webhook communication

### TradingView Webhook Setup

1. Add the Pine Script indicator to TradingView
2. Configure webhook URL: `http://your-server-ip:80/webhook`
3. Set up alert conditions in TradingView
4. Configure alert message format:
```json
{
  "symbol": "BTCUSDT",
  "command": "buy",
  "qty": 0.001
}
```

## Usage

### Starting the Bot

```bash
python app.py
```

The bot will start listening on port 80 for webhook signals.

### Webhook Endpoint

- **URL**: `/webhook`
- **Method**: POST
- **Content-Type**: application/json

#### Request Format
```json
{
  "symbol": "BTCUSDT",
  "command": "buy",
  "qty": 0.001
}
```

#### Response
- **Success**: `"ok"`
- **Error**: Exception details logged

## Risk Management

- **Stop-Loss**: Automatically set at 10% from entry price
- **Take-Profit**: Set at 3x the stop-loss distance
- **Position Sizing**: Calculated based on risk per trade
- **Order Management**: Closes existing orders before new trades

## Security Considerations

- **API Keys**: Never commit API credentials to version control
- **Webhook Security**: Use HTTPS in production
- **Rate Limiting**: Implement rate limiting for webhook endpoints
- **Error Handling**: Monitor logs for failed trades

## File Structure

```
TradingBot/
├── app.py                 # Flask webhook server
├── binance.py            # Binance API integration
├── globals.py            # Configuration and API keys
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── .gitignore           # Git ignore rules
├── message.txt          # Python implementation of kNN strategy
├── pinescript indicator.txt      # Pine Script indicator
└── GT- ML kNN pinescript.txt    # Original Pine Script strategy
```

## Monitoring

### Logs
- Check console output for trade executions
- Monitor webhook requests and responses
- Track API errors and rate limits

### Performance
- Monitor trade success rate
- Track profit/loss metrics
- Review risk management effectiveness

## Troubleshooting

### Common Issues

1. **API Errors**: Check API credentials and permissions
2. **Webhook Not Receiving**: Verify server accessibility and firewall settings
3. **Order Failures**: Check account balance and trading permissions
4. **Rate Limits**: Implement delays between trades

### Debug Mode

Enable debug logging by modifying `app.py`:
```python
app.run(debug=True, port=server_port, host='0.0.0.0')
```

## Disclaimer

This trading bot is for educational purposes. Cryptocurrency trading involves significant risk. Always:

- Test thoroughly on testnet before mainnet
- Start with small position sizes
- Monitor the bot continuously
- Understand the risks involved

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and questions:
- Check the troubleshooting section
- Review logs for error details
- Test with small amounts first 