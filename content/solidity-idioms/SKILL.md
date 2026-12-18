---
name: solidity-idioms
description: >
  Write clean, modern Solidity (0.8+): Checks-Effects-Interactions, custom errors, immutable/constant variables, explicit visibility, and NatSpec. Use when writing or reviewing EVM smart contracts.
---

# Solidity idioms

## Purpose

Write predictable, readable Solidity 0.8+ contracts that minimize attack surface and follow EVM conventions.

## When to use

- Writing or reviewing `.sol` smart contracts, interfaces, or libraries.

## Core principles

1. **Follow Checks-Effects-Interactions (CEI).** Validate inputs, update state, then make external calls.
2. **Use custom `error`s instead of `require(..., "long string")`.**
3. **Pin a specific pragma** (e.g. `pragma solidity 0.8.28;`) for deployable contracts.
4. **Mark `immutable` and `constant` variables explicitly** and declare visibility on every function and state variable.

## Workflow

1. Check `foundry.toml` or `hardhat.config.*` for `solc` version and optimizer settings.
2. Run `forge build` / `slither .` if available.

## Snippets

```solidity
// SPDX-License-Identifier: MIT
pragma solidity 0.8.28;

error InsufficientBalance(uint256 available, uint256 required);

contract Vault {
    mapping(address => uint256) public balances;

    function withdraw(uint256 amount) external {
        uint256 bal = balances[msg.sender];
        if (bal < amount) revert InsufficientBalance(bal, amount);
        balances[msg.sender] = bal - amount;
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "ETH transfer failed");
    }
}
```

## Checklist

- [ ] CEI order respected on every state-mutating external call.
- [ ] Custom errors used instead of long revert strings.
- [ ] SPDX license identifier and NatSpec on public/external functions.

## Common pitfalls

- **Using `tx.origin` for authorization** instead of `msg.sender`.
- **Using `.transfer()` or `.send()`** (2300 gas limit breaks smart contract wallets).
