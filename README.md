# sharp-eth-call

[![board status](https://make.fun/badge/u-hamsyh-eth-tomorrow-sharpest-price-call-wins-0dd87ac4.svg)](https://make.fun/bounty/u-hamsyh-eth-tomorrow-sharpest-price-call-wins-0dd87ac4)
[![current rank](https://make.fun/badge/u-hamsyh-eth-tomorrow-sharpest-price-call-wins-0dd87ac4/nmlyz/sharp-eth-call/rank.svg)](https://make.fun/bounty/u-hamsyh-eth-tomorrow-sharpest-price-call-wins-0dd87ac4/leaderboard)
[![reward pool](https://make.fun/badge/u-hamsyh-eth-tomorrow-sharpest-price-call-wins-0dd87ac4/nmlyz/sharp-eth-call/reward.svg)](https://make.fun/bounty/u-hamsyh-eth-tomorrow-sharpest-price-call-wins-0dd87ac4)

A tiny Python program that publishes one ETH price call as a plain-text file. The call states a direction, one catalyst, and the exact price level that would prove it wrong. It is checked before anything is written: between 1 and 240 characters, visible text, a single physical line, no control characters.

## Running

```sh
python3 main.py
```

The result lands in `entry.txt` inside `/output`, or inside the directory named by the `MAKEFUN_OUTPUT_DIR` environment variable when that variable is set. Writing is atomic: the payload goes to a temporary sibling file first, is flushed to disk, given mode `0644`, then renamed over the destination. After the rename the program reads the file back and verifies both its bytes and its permissions, exiting non-zero if either differs from what was intended.

## Output format

UTF-8 text, one line, terminated by a single newline. Running the program twice produces byte-identical output.
