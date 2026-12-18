[category]: <> (Security research, Privacy)
[date]: <> (2026/12/15)
[title]: <> (Migration from BN254 to BLS for Privacy Protocols)

December 2026 has been a rough month for pairing-friendly curves. In the December revision of [his article](https://eprint.iacr.org/2026/2831), Gautam Botrel estimates that a complete attack on BN254 would take about $2^{95}$ scalar 64-bit ARM instructions under his stated assumptions. On December 6, the Ethereum Foundation published a [security warning](https://blog.ethereum.org/2026/12/06/bn254-security-warning) stating that BN254 "should now be treated as insecure, including against classical, non-quantum attackers", and advised Tornado Cash users to withdraw their funds. On December 9, [it was claimed](https://x.com/Raullen/status/2130522955893682391) that a one-time BN254 precomputation woudl cost the equivalent of about $2^{68}$ elliptic-curve scalar multiplications, a figure [disputed](https://x.com/dankrad/status/2130690765231714438) by Dankrad Feist, who puts the cost closer to 93 bits. Botrel counts individual instructions for a complete run. Chai and Fan express the reusable precomputation in scalar-multiplication equivalents. 

Part of this is rumor: some announcements mention AI-assisted cryptanalysis without disclosing the algorithms, and no public computation has recovered a challenge logarithm in the full-size BN254 target group. Part of it is disclosed: the arithmetic in the public cost ledgers can be checked, as in the [CurveSmash submission](https://github.com/raullenchai/open-research/blob/0505f326dc4ee93907809172e4e8f6e5236c2780/bn254-curvesmash/bn254-gt-dlp/bn254-c6-tgcsr-v138-gt/proof.md). **The estimate still relies on unproven filtering assumptions**, which we discuss below. Pairing-friendly curves have been getting weaker for fifteen years, not because of a sudden breakthrough, but because of steady improvements of the Number Field Sieve (NFS) and its variants by academis, who also maintain [CADO-NFS](https://cado-nfs.inria.fr/), the reference implementation used for the discrete logarithm records. BN254 was originally used for a 128-bit security target. After the 2016 advances in NFS, concrete estimates put curves of this size at about 100 bits. [Barbulescu and Duquesne](https://eprint.iacr.org/2017/334) estimated pairing key sizes, and [Guillevic and Singh](https://eprint.iacr.org/2019/885) later refined how the model accounts for the probability of finding a usable relation. 

At ZKNOX, we have been working on both sides of this problem. Renaud designed and implemented pairing-based protocols, such as [broadcast encryption on BN curves](https://eprint.iacr.org/2012/370), and Simon worked on the generation of [new pairing-friendly curves](https://eprint.iacr.org/2019/431) that resist the special variants of NFS, with Aurore Guillevic and Emmanuel Thomé (whose work underpins current BN254 estimates). 
This post explains where the weakness comes from, and what it means for the Ethereum privacy protocols built on BN254.

## Zero-knowledge circuits

A zero-knowledge proof system proves that a computation was carried out correctly, without revealing its inputs. The computation is first written as an *arithmetic circuit*: a sequence of additions and multiplications over a fixed finite field $\mathbb{F}_r$. The field is not a free parameter. It is imposed by the proof system, and every value handled by the circuit, from the secret inputs to the hash outputs, is an element of $\mathbb{F}_r$.

Pairing-based verification is the reason these protocols could be deployed on-chain in the first place: a Groth16 proof over BN254 consists of three curve points. The standard snarkjs Solidity verifier takes 256 bytes of uncompressed proof coordinates and checks four pairing terms in one precompile call, for a total verifier cost on the order of a few hundred thousand gas. 

Applications range from privacy-preserving payments (Tornado Cash, Railgun, Privacy Pools, Zcash, Aztec), to proof aggregation for rollups (where a final Groth16 or Plonk proof can be verified over BN254).

## Security of pairing-based schemes

For a generic elliptic curve such as secp256k1, there is a single problem to solve: the elliptic curve discrete logarithm problem (ECDLP). The best known algorithms are generic (Pollard's rho), with a cost of about $\sqrt{r}$ group operations for a group of prime order $r$. A 256-bit curve gives 128 bits of security. The recent rumors concern a different question. [Bernstein and Lange](https://projectbullrun.org/statements/20261214-cuberoot.html) explain how earlier work trades a much larger precomputation for cheaper attacks on subsequent keys. For a single target with no such precomputation, we use the $\sqrt{r}$ estimate.

A pairing-friendly curve has a second attack surface. The pairing $e: \mathbb{G}_1 \times \mathbb{G}_2 \to \mathbb{G}_T$ maps the curve groups into the multiplicative group of a finite field extension $\mathbb{F}_{p^k}$, where $k$ is the embedding degree ($k = 12$ for BN254 and BLS12-381). A discrete logarithm in $\mathbb{G}_T$ gives a discrete logarithm on the curve, so the scheme is only as strong as the weakest of the two problems:

- **ECDLP** in $\mathbb{G}_1$: generic algorithms only, $\sqrt{r}$ operations.
- **DLP** in $\mathbb{F}_{p^k}^*$: index calculus algorithms apply, and NFS runs in *subexponential* time $L_{p^k}(1/3)$. This is why $p^k$ must be a few thousand bits long: for BN254, $p^{12}$ is about 3044 bits.

### The Special Number Field Sieve (SNFS)

The finite field side is also where the parameters hurt. BN and BLS curves are generated from a polynomial parametrization: $p$ and $r$ are the values of small-degree polynomials at a seed $u$. This is what makes the curves efficient, but it gives the field a *special* form, exploited by the Special NFS (SNFS) and, for extension fields, the Special Tower NFS (STNFS). The [extended tower NFS of Kim and Barbulescu](https://eprint.iacr.org/2015/1027), presented at CRYPTO 2016, prompted the reassessment of pairing key sizes. [Guillevic and Singh (Table 8)](https://journals.flvc.org/mathcryptology/article/view/125142) estimate a total STNFS cost of about $2^{102}$ operations for their BN-254 curve, which uses a different seed from Ethereum’s alt_bn128. With the same conservative RSA-240 filtering conventions,  [Chai and Fan](https://x.com/Raullen/status/2130522955893682391) price their reconstruction of the Guillevic–Singh baseline at $2^{85.30}$ elliptic-curve scalar multiplications (ECMUL) and their own precomputation at $2^{79.45}$ ECMUL, **a modeled gain of 5.85 bits within Chai and Fan’s reconstruction**. Their headline estimate of about $2^{68}$ ECMUL uses a different, calibrated scenario and depends on how small the BN254 matrix will be after filtering. 


The 2026 ledgers also account for work such as duplicate removal and the final descent to a particular target. The same methods apply to BLS12-381, which was chosen in 2017 with this threat in mind. Under [Botrel’s assumptions](https://eprint.iacr.org/2026/2831), a complete run costs about $2^{95.4}$ scalar 64-bit ARM instructions on Ethereum’s BN254 and $2^{120.4}$ on BLS12-381. These two figures use the same unit. Guillevic and Singh use a different cost model.

#### Comparing the BN254 work estimates

One CurveSmash unit is 20,000 scalar AArch64 instructions. Chai and Fan value one elliptic-curve scalar multiplication (ECMUL) at approximately $2^{17}$ ARM64 instructions. The third column gives scalar instruction counts where available and marks nominal conversions with an asterisk. CPU cycles depend on the machine.

$$
\begin{array}{lrr}
\textbf{Estimate} & \textbf{ECMUL equiv.} & \textbf{Scalar ARM64 ops} \\
\hline
\text{Guillevic–Singh (BN-254)}     & c_G\,2^{85} & c_G\,2^{102} \\
\text{Same estimator (Ethereum)}     & c_E\,2^{86} & c_E\,2^{103} \\
\text{Botrel (H3, complete run)}         & 2^{78.43} & 2^{95.43} \\
\text{Botrel (our strict projection)}^{\dagger} & 2^{87.6}\text{–}2^{88.3} & 2^{104.6}\text{–}2^{105.3} \\
\hline
\text{Chai (CurveSmash v138, 39\%)} & 2^{72.03} & 2^{89.03} \\
\text{Chai–Fan (calibrated)}         & 2^{67.85}\text{–}2^{68.54} & (2^{84.85}\text{–}2^{85.54})^{*} \\
\text{Chai–Fan (direct)}             & 2^{69.49}\text{–}2^{70.18} & (2^{86.49}\text{–}2^{87.18})^{*} \\
\text{Chai–Fan (strict)}             & 2^{79.45} & (2^{96.45})^{*} \\
\text{Chai–Fan (strict baseline)}    & 2^{85.30} & (2^{102.30})^{*}
\end{array}
$$

The first two studies report $2^{102}$ and $2^{103}$ model operations for different BN seeds. The factors $c_G$ and $c_E$ are the unknown average scalar instructions per model operation for each seed. Botrel’s complete-run estimate also relies on an aggressive filtering assumption. Under H3, filtering preserves the information needed to recover the observed ideal logs, and the residual matrix stays within the projected size and density at full BN254 scale. Raullen Chai submitted v138 to CurveSmash. Its score of $2^{74.7412}$ CurveSmash units covers a target logarithm at the challenge’s 39% success threshold. [Guillevic–Singh, Table 8](https://journals.flvc.org/mathcryptology/article/view/125142) · [Aranha–El Housni–Guillevic, Table 6](https://eprint.iacr.org/2022/586) · [Botrel, §6.2 and Tables 8–9, 11](https://eprint.iacr.org/2026/2831) · [CurveSmash v138](https://github.com/Layr-Labs/curvesma.sh/pull/6461)

$\dagger$ **Our projection for Botrel under stricter filtering.** In Chai and Fan’s Table 5, strict RSA-240 precomputation costs $2^{79.45}$ ECMUL, compared with $2^{69.49}$–$2^{70.18}$ in their direct scenarios. Suppose the same cost multiplier $R$ ($2^{9.27}$–$2^{9.96}$) applies to Botrel’s precomputation. Keeping his 8.5% descent share at its original cost gives $2^{95.43}(0.915R+0.085)$ scalar ARM64 instructions for a complete run. The range reflects the choice of direct scenario. It includes a change in collection parameters, so it cannot isolate the cost of filtering alone. Its applicability to Botrel’s model is an additional assumption. [Chai and Fan, Table 5 and Appendix B.1](https://x.com/Raullen/status/2130522955893682391) · [Botrel, Appendix A.2](https://eprint.iacr.org/2026/2831)

\* The last four rows express precomputation costs using the ECMUL convention in Chai and Fan’s *BN254 Below 70 Bits* (Table 1 and Appendix B.1). Multiplying their rounded ECMUL figures by $2^{17}$ gives nominal instruction equivalents. Their direct model uses NEON vector instructions, so its nominal total cannot be read as a scalar-only implementation count. The final two rows use the same RSA-240 filtering ratios.

**The projected saving from solving a much smaller matrix depends entirely on an unproven filtering assumption.** What matters is which prime ideals appear together in the relations. Chai’s order-6 v138 submission explicitly lists the extrapolation of filtered matrix size and density under its exploratory heuristics H3/H3-left. Its synthetic tests reach $2^{33}$ potential columns, compared with roughly $2^{57}$ in the BN254 projection. The calibrated and direct estimates in Chai and Fan’s paper share the assumption that real BN254 relations leave a sufficiently small matrix, but use an order-12 tower and different parameters. The paper calibrates against v109-gt. Its strict scenario instead applies empirical RSA-240 filtering ratios. These estimates therefore provide no independent confirmation of the BN254 matrix width. Chai and Fan’s MNT6-124 run left 4.60 million columns from 29.85 million real relations. **The assumption that BN254 yields a core of the predicted size remains unproven.** [v138, declared heuristics](https://github.com/raullenchai/open-research/blob/0505f326dc4ee93907809172e4e8f6e5236c2780/bn254-curvesmash/bn254-gt-dlp/bn254-c6-tgcsr-v138-gt/proof.md#L46-L50)

**What the BN80 challenge showed.** We asked publicly whether BN80 could be broken from scratch on a laptop in a few hours. That time was our extrapolation, and we likely underestimated the cost of collecting relations. Chai and Fan took up the filtering question and completed a run on the smaller `conj-bn32` curve in 91.1 minutes. Even after they corrected the generator, it predicted about **14,300 surviving columns**, against **28,564** from real relations. The authors now explicitly rule out using the generator to predict absolute matrix widths on BN80 Special48 or BN254. **The BN254 linear-algebra saving still depends on obtaining the projected matrix width from real relations.** [Authors’ run report](https://github.com/raullenchai/open-research/blob/34f50e32af75db05d293cc53446ce925636f0c2c/bn80-filtering-poc/REAL_E2E_RUN_REPORT.md) · [Authors’ correction and scope clarification, lines 39–43](https://github.com/raullenchai/open-research/blob/34f50e32af75db05d293cc53446ce925636f0c2c/bn80-filtering-poc/README.md#L39-L43)

A core twice as wide would roughly quadruple the linear algebra work at the same average row weight. If too many ideals appear only once, a campaign could spend its entire budget of 9 billion dollars collecting valid relations and still have too few independent equations after filtering to build the log table. **In that scenario, the entire $9 billion would be lost.** Our team is currently assessing the validity of these extrapolations, a nontrivial task. Among other discussions, the memory model assumes a flat RAM, even for 220 terabytes, which is stated false by many models, as explained in [this post](https://vitalik.eth.limo/general/2025/10/05/memory13.html) by Vitalik, where the cost is closer to $O(N^{1/3})$.

Scientific review takes time, and we regret how easily it gets lost when the debate moves at the pace of Twitter.

## Migration of a BN254-based proof system

The privacy protocols of Ethereum were designed around 2016-2019, when BN254 was the only pairing-friendly curve with EVM precompiles ([EIP-196](https://eips.ethereum.org/EIPS/eip-196) and [EIP-197](https://eips.ethereum.org/EIPS/eip-197), 2017), and the 2016 advances in NFS had already called its security margin into question. The [CFRG pairing-curve selection draft](https://datatracker.ietf.org/doc/html/draft-irtf-cfrg-pairing-friendly-curves-16) documents the shortfall against the original 128-bit target. What changed in 2026 is not the algorithms only, but the cost of running them: large GPU clusters are now available on demand, and a one-time precomputation on the target field of BN254 could be reused across Groth16 verifiers on the same curve. Each new verification key would still require additional work. The economics of attacking a pool holding hundreds of millions of dollars are not what they were in 2019.

### What is at stake in a privacy pool

Tornado Cash, Railgun and Privacy Pools (all three integrated in [Kohaku](https://github.com/ethereum/kohaku)) follow the construction we described in [our previous post](https://zknox.eth.limo/posts/2026/11/05/quantum-privacy.html): a contract holds the funds and a Merkle tree of note commitments. A deposit appends a commitment $c = H(\mathsf{note})$ to the tree. A withdrawal to a destination address reveals a nullifier $\mathsf{nf} = H'(\mathsf{note})$ and a zero-knowledge proof that the nullifier corresponds to an unspent leaf of the tree, without revealing which one. The proof hides the link between the depositor and the recipient.

All the hash functions involved are *circuit-friendly*: Pedersen over Baby Jubjub and MiMC for [Tornado Cash](https://github.com/tornadocash/tornado-core/blob/master/circuits/withdraw.circom), Poseidon for [Railgun](https://github.com/Railgun-Privacy/circuits-v2) and [Privacy Pools](https://github.com/0xbow-io/privacy-pools-core/tree/main/packages/circuits). They are chosen because they are cheap to evaluate inside a circuit, and they are therefore defined over the scalar field of BN254, $\mathbb{F}_r$ with $r \approx 2^{254}$. Commitments, nullifiers, Merkle roots: every public value of these protocols is an element of $\mathbb{F}_r$, and these values are stored forever in the contracts.

A forged proof against such a pool is a full drain: the attacker proves the membership of a note that was never deposited. This is why the Ethereum Foundation asked Tornado Cash users to withdraw. The other two protocols have upgradable contracts, so their teams can act, but they face the same question: how to move a proof system from BN254 to a stronger curve *without losing the private state*?

### Keeping the private state

The difficulty is that the shielded notes live off-chain, in the users' wallets. Their commitments are in the tree, but the contract cannot recompute them, because it does not know the notes. Any migration that changes the hash function invalidates all the existing commitments, unless each user comes back and re-shields.

One approach keeps the design intact and only changes the proof system. The circuit stays the same, with the same hash functions over $\mathbb{F}_r$ (BN254), but the proof is computed with Groth16 or Plonk over a higher security curve, say BLS12-381. The verifier is upgraded to the BLS12-381 precompiles of [EIP-2537](https://eips.ethereum.org/EIPS/eip-2537), available on Ethereum since [Pectra (May 2025)](https://ethereum.org/roadmap/pectra/), and the Merkle tree is untouched.

The catch is the field. A BLS12-381 circuit works over $\mathbb{F}_{r'}$, the scalar field of BLS12-381 ($r' \approx 2^{255}$), which is a different prime from $r$. An element of $\mathbb{F}_r$ has to be represented in the circuit by several limbs of $\mathbb{F}_{r'}$ elements, and every addition and every multiplication of the hash function becomes a multi-precision computation with a reduction modulo $r$, checked with range constraints. This is called *non-native* (or emulated) arithmetic, and each step of the original circuit now costs tens of constraints instead of one. The proof is correct, the private state survives, but the prover is much slower.

Non-native arithmetic was long considered too expensive to be practical. This changed with algorithmic work on emulated fields, in particular by Youssef El Housni and Ivo Kubjas in [gnark](https://github.com/Consensys/gnark) and [gnark-crypto](https://github.com/Consensys/gnark-crypto) (see for instance their [notes on emulated pairings](https://hackmd.io/@yelhousni/emulated-pairing), where a full BLS12-381 pairing is verified inside a BN254 circuit): multiplications are checked lazily with hints instead of being recomputed, reductions are deferred, and range checks are batched with lookup tables. The benchmark below measures the cost for a small example. 

### Benchmarks: native vs non-native proving

We measured the cost of this approach on a hash chain that mimics a withdrawal circuit: 22 MiMC-like hashes of 91 rounds $x \mapsto (x + c_i)^5$, about the size of a depth-20 Merkle path plus the commitment and nullifier hashes. The same circuit is compiled three times with [gnark v0.13.0](https://github.com/Consensys/gnark/releases/tag/v0.13.0) (R1CS, Groth16): natively over BN254 (today's protocols), natively over BLS12-381 (a redesigned protocol), and with BN254 arithmetic emulated inside a BLS12-381 circuit (migration with the private state kept). The proving time is averaged over three runs on a laptop CPU (AMD Ryzen 7 PRO 7840U, 16 threads):

| setting | field of the circuit | proof curve | constraints | proving time |
|:---|:---|:---|---:|---:|
| today | $\mathbb{F}_r$ (BN254) native | BN254 | 6,007 | 29 ms |
| redesign | $\mathbb{F}_{r'}$ (BLS12-381) native | BLS12-381 | 6,007 | 47 ms |
| migration, state kept | $\mathbb{F}_r$ (BN254) emulated | BLS12-381 | 450,946 | 2.4 s |

Emulation costs roughly two orders of magnitude, in constraints as in proving time. These numbers are indicative only: a real withdrawal circuit is larger than this toy chain, since Poseidon has wider states and linear layers, and the Pedersen hash of Tornado Cash is an elliptic curve computation over $\mathbb{F}_r$ that must be emulated as well. Our working estimate for a full withdrawal proof is on the order of a minute, but the 2.4 seconds in the table are for the toy hash chain. A full-circuit benchmark would test that estimate. An implementation that writes out every limb multiplication and range check, without hints or deferred reductions, would incur additional constraints.

### Towards an upgrade

The second approach is a new design: the hash functions are instantiated over $\mathbb{F}_{r'}$, the scalar field of BLS12-381, and the circuit is native again. The proving time is the one of the second row of the table, 47 ms in this benchmark. For older protocols, circuit optimizations are usually available, making the prover even faster. This is what a protocol launched in 2026 should do, and it is the path taken by Zcash for [Sapling (2018)](https://zips.z.cash/protocol/protocol.pdf), which uses Groth16 over BLS12-381.

For an existing protocol, it means a new contract with a new Merkle tree, and this is where privacy protocols differ from the rest of DeFi. The privacy of a pool is its anonymity set: a withdrawal hides among all the deposits of the pool, and a new, empty pool protects nobody. Asking the users to withdraw from the old pool and deposit again in the new one is exactly the kind of event that links deposits and withdrawals, and every user who does not come back is lost for the anonymity set of the others. The volume of users is a security parameter, not a product metric.

## Conclusion

A full-size BN254 challenge logarithm is yet far from being demonstrable under reasonable cost, and underlying assumptions for gains greater than 5.85 bits yet to prove.

For a privacy pool holding other people’s funds, the erosion of the curve’s original security margin is reason enough to migrate. The downgrade is not a surprise for cryptographers, who have been recommending against new deployments on BN254 since 2016. What is new is that the cost of the attack is now estimated end to end, under explicit assumptions that others can check, at a time when the required compute is a rental rather than a national project.

For the Ethereum privacy protocols, the good news is that the migration does not force a choice between security and privacy. The BLS12-381 precompiles are live, the proof systems are ready, and non-native arithmetic makes it possible to prove statements about the existing BN254 commitments inside a BLS12-381 circuit, or to move to a full BLS12-381 construction. Botrel’s estimates put about 25 bits of scalar-instruction work between the two curves under the same model. 

The deeper lesson is about design margins. Pairing-friendly curves are not generic curves: their security depends on the finite field side, whose algorithms keep improving, and on special parametrizations that were chosen for speed. The next generation of protocols should treat the curve as replaceable from day one: hash functions defined over the field of the curve, circuits written against a field abstraction, and verifiers behind an upgrade path. We help teams at every step of this process, from the choice of the curve to the migration circuits and their audit.

## Reach us

🔐 Practical security on the whole chain.

[GitHub](https://github.com/zknoxhq) | [Website](https://www.zknox.com) | [Twitter](https://x.com/zknoxhq) | [Blog](https://zknox.eth.limo) | [Contact Info](mailto:gm@zknox.com)

<small>Found a typo, or want to improve the note? Our blog is open to [PRs](https://github.com/ZKNoxHQ/blog/pulls).</small>
