---
name: solidity-security
description: >
  Audit and harden Solidity smart contracts: reentrancy protection, access control, integer precision/rounding, ERC-20 return value quirks, and upgradeable proxy storage layout. Use when reviewing or securing smart contracts.
---

# Solidity security

## Purpose

Prevent common EVM vulnerabilities before deployment through strict invariants and defense-in-depth.

## When to use

- Auditing smart contracts, DeFi math, token integrations, or proxy upgrades.

## Core principles

1. **Guard against reentrancy** with CEI plus `ReentrancyGuard` on state-critical external calls.
2. **Use `SafeERC20`** (`safeTransfer`, `safeTransferFrom`) for arbitrary ERC-20 tokens (some do not return `bool`).
3. **Multiply before dividing** to avoid truncation loss, and round against the user/in favor of the protocol.
4. **Protect proxy `initialize()`** with `initializer` and `_disableInitializers()` in the implementation constructor.

## Workflow

1. Map every external call, delegatecall, and privileged role.
2. Run static analysis (`slither`) and invariant/fuzz tests.

## Snippets

```solidity
// Always multiply before dividing to preserve precision
uint256 fee = (amount * feeBps) / 10_000;
```

## Checklist

- [ ] Every privileged function has explicit access control (`onlyOwner` / `AccessControl`).
- [ ] No uninitialized implementation contracts.
- [ ] No spot-price AMM reserves used as manipulation-prone oracles.

## Common pitfalls

- **Storage slot collisions** when reordering fields in upgradeable contracts.
