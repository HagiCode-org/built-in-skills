---
name: solidity-testing-foundry
description: >
  Test Solidity contracts with Foundry (forge test): unit tests, stateless fuzzing, stateful invariant tests, fork testing, and cheatcodes (vm.prank, vm.expectRevert). Use when writing or running Foundry tests.
---

# Solidity testing with Foundry

## Purpose

Verify contract invariants across thousands of randomized inputs and mainnet forks with Foundry.

## When to use

- Writing `.t.sol` tests with `forge-std/Test.sol`.

## Core principles

1. **Write fuzz tests (`function testFuzz_...(uint256 x)`)** with `bound(x, min, max)` instead of `vm.assume` when narrowing large ranges.
2. **Write stateful `invariant_*` tests** for protocol-wide accounting invariants (e.g. `totalSupply == sum(balances)`).
3. **Assert exact revert selectors** with `vm.expectRevert(abi.encodeWithSelector(...))`.

## Workflow

1. Run `forge test -vvv`.
2. Run `forge coverage` to find untested branches.

## Snippets

```solidity
function testFuzz_WithdrawNeverExceedsDeposit(uint256 amount) public {
    amount = bound(amount, 1, 100 ether);
    vm.deal(alice, amount);
    vm.startPrank(alice);
    vault.deposit{value: amount}();
    vault.withdraw(amount);
    vm.stopPrank();
    assertEq(vault.balances(alice), 0);
}
```

## Checklist

- [ ] All `forge test` unit, fuzz, and invariant suites pass.
- [ ] Edge cases (0, max uint, unauthorized caller) explicitly tested.

## Common pitfalls

- **Using `vm.assume` with narrow conditions** causing Foundry to reject too many fuzz runs.
