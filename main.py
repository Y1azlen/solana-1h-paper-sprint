import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

EMA_FAST = 12
EMA_SLOW = 48
MOM_BARS = 6
ATR_N = 14
VOL_TARGET = 0.015
STOP_ATR = 2.5
TRAIL_ATR = 2.0
MAX_HOLD = 48
COOLDOWN = 6
MAX_SLIPPAGE_BPS = 100

# Per-symbol history built from batches (warm-up bars included).
history = {}
# Per-symbol open-trade bookkeeping: entry price, peak close, bars held.
trades = {}
cooldown_until = {}
bar_index = 0


def ema_series(values, span):
    if len(values) < span:
        return None
    value = sum(values[:span]) / span
    k = 2.0 / (span + 1)
    for v in values[span:]:
        value = v * k + value * (1.0 - k)
    return value


def atr(bars, n=ATR_N):
    if len(bars) < n + 1:
        return None
    ranges = []
    for prev, cur in zip(bars[-n - 1:-1], bars[-n:]):
        ranges.append(max(
            cur["h"] - cur["l"],
            abs(cur["h"] - prev["c"]),
            abs(cur["l"] - prev["c"]),
        ))
    return sum(ranges) / len(ranges)


def on_batch(state, batch):
    global bar_index
    bar_index += 1
    orders = []
    for bar in batch.get("bars", []):
        symbol = bar["symbol"]
        bar = dict(bar)
        for k in ("o","h","l","c","v","volume","close","open","high","low"):
            if k in bar:
                try: bar[k]=float(bar[k])
                except Exception: bar[k]=0.0
        history.setdefault(symbol, []).append(bar)
    if state.warming_up:
        return []
    max_orders = state.hello["caps"]["max_orders_per_bar"]
    for symbol, bars in sorted(history.items()):
        if len(orders) >= max_orders:
            break
        closes = [b["c"] for b in bars]
        price = closes[-1]
        held = symbol in state.positions
        if symbol in trades and not held:
            trades[symbol]["held"] += 1
            if trades[symbol]["held"] > 2:
                del trades[symbol]
        a = atr(bars)
        if held and symbol in trades:
            t = trades[symbol]
            t["held"] += 1
            t["peak"] = max(t["peak"], price)
            fast = ema_series(closes, EMA_FAST)
            slow = ema_series(closes, EMA_SLOW)
            stop = a is not None and price < t["entry"] - STOP_ATR * a
            trail = a is not None and price < t["peak"] - TRAIL_ATR * a
            trend_off = fast is not None and slow is not None and fast < slow
            if stop or trail or trend_off or t["held"] >= MAX_HOLD:
                orders.append({
                    "side": "sell",
                    "symbol": symbol,
                    "qty": state.positions[symbol].qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
                if stop:
                    cooldown_until[symbol] = bar_index + COOLDOWN
                del trades[symbol]
            continue
        if held or symbol in trades or bar_index < cooldown_until.get(symbol, 0):
            continue
        if len(closes) < EMA_SLOW + MOM_BARS or a is None or price <= 0:
            continue
        fast = ema_series(closes, EMA_FAST)
        slow = ema_series(closes, EMA_SLOW)
        momentum = closes[-1] / closes[-1 - MOM_BARS] - 1.0
        if fast is None or slow is None or fast <= slow or price <= slow:
            continue
        if momentum <= 0:
            continue
        atr_pct = a / price
        scale = min(1.0, max(0.25, VOL_TARGET / atr_pct)) if atr_pct > 0 else 0.25
        slots = max(1, min(len(state.symbols), state.hello["caps"]["max_open_positions"]))
        notional = int(float(state.equity) / slots * scale)
        notional = min(notional, float(state.cash), float(state.weight_room(symbol)))
        if notional <= 0:
            continue
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": notional,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        })
        trades[symbol] = {"entry": price, "peak": price, "held": 0}
    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
