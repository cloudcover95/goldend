# JuniorAstra constellation filter (stage315)

JuniorAstra is a constellation filter. Star nodes are dim64
integer-milli rows with `present_mask` (absent never measured as
zero), quantized by exact integer `junior_absmean` (Winsor-P95 cap,
gamma ledger `(sum_capped, n)`, deadband tie to zero). Gaia I2_S
`0x24` internal, MS `0x49` export boundary only, code 3 refused.

The filter scores `11*dot - 9*ham_L1` at gate-320: margin above 0
etched, margin 0 photon-held, below 0 held, denominator keeping
photon and held. Constellation edges join etched stars, weighted by
agreement minus disagreement over jointly present cells. Narwhal
anchor touch recalls a star by its single max-magnitude cell.
FieldCore rings classify by gate margin outside any phase pass;
phase/species are derived metadata decide never reads.

Alias descriptor: JuniorAstra -> JuniorBitNetFieldCore,
AstraReason -> JuniorBitNetFieldReason; web3node `juniorastra`
stays pin:probe-only, zero slots. MCE temporals alignment/pin/
custody, actives bounds/flags/receipt, 7 strands, bare `mce`/`rope`
refused. MCP 13 read-only descriptors, no server.

Script ops: star, edge, filter, ring, status, note. Refused ops
(train, fetch, generate, private read/copy, registry/plane flip,
mint, socket, model_pull, ue5_launch, ml_kem, actuate) reject
before any step runs; every deny logs exact path and reason,
silent_deny sealed false. Registry 28/22, planes 6, narwhal plane
candidate, configv00, weights absent, train=false.

Staged only, no git. Destined goldend / JuniorHome rails integrate
candidate on Cloud's word. Rides pack128.
