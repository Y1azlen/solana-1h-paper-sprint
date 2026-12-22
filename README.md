# solana-1h-paper-sprint

[![make.fun · u-bryanphan-solana-1h-bar-paper-1071b92d](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-1071b92d) [![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d/Y1azlen/solana-1h-paper-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-1071b92d) [![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-1071b92d/Y1azlen/solana-1h-paper-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-1071b92d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-1071b92d)

Paper-trading bot for make.fun's Solana 1H bars: EMA trend filter,
momentum confirmation, ATR volatility sizing, hard stop and trailing
exit. No real funds are traded.

## Run

The grader runs `python3 main.py`; the bot speaks the bars-replay
protocol on stdin/stdout via the vendored SDK in `vendor/`.
