---
name: solidity-gas-optimization
description: >
  Optimize EVM gas usage without sacrificing safety: storage slot packing, calldata vs memory, caching storage reads in memory, and avoiding unbounded loops. Use when optimizing Solidity gas costs.
---

# Solidity gas optimization

## Purpose

Reduce deployment and runtime gas by minimizing SLOAD/SSTORE operations and calldata copies.

## When to use

- Optimizing hot paths, loops, or struct layouts in Solidity.

## Core principles

1. **Pack struct fields** into 32-byte storage slots where smaller types (`uint128`, `uint64`, `bool`) sit together.
2. **Cache storage variables in local stack variables** before reading them multiple times.
3. **Use `calldata` instead of `memory`** for read-only external function array/struct/string parameters.
4. **Never loop over unbounded user-controlled arrays** on-chain (gas DoS).

## Workflow

1. Benchmark with `forge test --gas-report` before and after.

## Snippets

```solidity
struct PackedOrder {
    address owner;     // 20 bytes
    uint64 createdAt;  // 8 bytes
    uint32 amount;     // 4 bytes -> fits in 1 storage slot (32 bytes)
}
```

## Checklist

- [ ] `forge test --gas-report` confirms measurable savings.
- [ ] No unbounded loops over dynamic storage arrays.

## Common pitfalls

- **Using `uint8` for standalone loop counters** (costs extra masking gas vs `uint256`).
