// Pure-JavaScript implementation of QEPest (Avram et al., J. Cheminform. 2014, 6:42)
// Exact numeric parity with pythonQEPest (v2.0.1).

export const QEPEST_COEFFICIENTS = Object.freeze({
  herb: [
    [70.77, 283.0, 84.97, -1.185],     // MW
    [93.81, 3.077, 1.434, 0.6164],     // LogP
    [117.6, 2.409, 1.567, 7.155],      // HBA
    [233.4, 0.4535, -1.48, 4.47],      // HBD
    [84.7, 4.758, -2.423, 5.437],      // RB
    [301.8, 1.101, 0.8869, -22.81],    // arR
  ],
  insect: [
    [76.38, 298.3, 83.64, 1.912],
    [74.27, 4.555, -2.193, -2.987],
    [139.4, 1.363, 1.283, 0.5341],
    [670.6, -1.163, 0.7856, 0.7951],
    [65.49, 6.219, -2.448, 5.318],
    [287.5, 0.305, 1.554, -88.64],
  ],
  fung: [
    [51.03, 314.2, -56.31, 2.342],
    [50.73, 3.674, -1.238, 2.067],
    [73.79, 1.841, 1.326, 0.5158],
    [164.7, -0.9762, -2.027, 1.384],
    [40.91, 1.822, 2.582, 0.6235],
    [134.4, 0.8383, 1.347, -31.17],
  ],
});

export const QEPEST_NORMALISERS = Object.freeze({
  herb: [69.5849922, 94.4228257, 120.4572352, 228.1589796, 89.7012502, 276.9634213],
  insect: [78.2919965, 71.2829691, 133.9224801, 331.170104, 70.5540709, 193.0023343],
  fung: [53.3719946, 52.773116, 73.7976536, 144.9887053, 41.4385926, 102.3024319],
});

export const PRESET_MOLECULES = Object.freeze([
  { text: "Aspirin", value: "CC(=O)Oc1ccccc1C(=O)O" },
  { text: "Ibuprofen", value: "CC(C)Cc1ccc(cc1)C(C)C(=O)O" },
  { text: "Caffeine", value: "CN1C=NC2=C1C(=O)N(C(=O)N2C)C" },
  { text: "Anthracene", value: "c1ccc2c(c1)ccc3c2cccc3" },
  { text: "Diclofenac", value: "CC1=CC=C(C=C1)C2=C(C=NN2C3=CC=C(C=C3)S(=O)(=O)N)C(F)(F)F" },
  { text: "2, 2-DPA", value: "Clc1ccc(cc1)C(c2ccc(Cl)cc2)C(=O)O" },
  { text: "Clopyralid", value: "C1=CC(=NC(=C1Cl)C(=O)O)Cl" },
]);

export function computeDf(x, a, b, c, o) {
  const z = (x - b) / c;
  return a * Math.exp(-Math.exp(-z) - z + 1.0) + o;
}

export function roundTo4(value) {
  if (!Number.isFinite(value)) return 0.0;
  return Number(value.toFixed(4));
}

/**
 * Score a 6-descriptor vector [MW, LogP, HBA, HBD, RB, arR].
 * Throws RangeError when a descriptor evaluates outside the log domain (matching pythonQEPest).
 */
export function scoreVector(descriptors) {
  if (!Array.isArray(descriptors) || descriptors.length !== 6) {
    throw new Error(`Expected 6 descriptors [MW, LogP, HBA, HBD, RB, arR], got ${descriptors?.length}`);
  }
  const values = descriptors.map((v, idx) => {
    const num = Number(v);
    if (!Number.isFinite(num)) {
      throw new Error(`Descriptor at index ${idx} must be a finite number`);
    }
    return num;
  });

  const out = {};
  for (const pest of ["herb", "insect", "fung"]) {
    const coeffs = QEPEST_COEFFICIENTS[pest];
    const norms = QEPEST_NORMALISERS[pest];
    let logSum = 0.0;

    for (let i = 0; i < 6; i++) {
      const [a, b, c, o] = coeffs[i];
      const df = computeDf(values[i], a, b, c, o);
      const normVal = norms[i] !== 0 ? df / norms[i] : 0.0;
      if (normVal <= 0) {
        throw new RangeError(
          `Descriptor out of QEPest domain for ${pest} (index ${i}, value=${values[i]})`
        );
      }
      logSum += Math.log(normVal);
    }

    const score = Math.exp(logSum / 6);
    out[`qe_${pest}`] = Number.isNaN(score) ? 0.0 : roundTo4(score);
  }
  return out;
}

export function scoreDescriptors(desc) {
  return scoreVector([
    desc.mol_weight ?? 0,
    desc.log_p ?? 0,
    desc.hbond_acceptors ?? 0,
    desc.hbond_donors ?? 0,
    desc.rotatable_bonds ?? 0,
    desc.aromatic_rings ?? 0,
  ]);
}

/**
 * Extract the 6 QEPest descriptors from RDKit.js mol.get_descriptors() JSON string or object.
 */
export function extractDescriptorsFromRdkit(raw) {
  const data = typeof raw === "string" ? JSON.parse(raw) : raw;
  return {
    mol_weight: Number(data.exactmw ?? data.amw ?? 0),
    log_p: Number(data.CrippenClogP ?? data.logp ?? 0),
    hbond_acceptors: Number(data.NumHBA ?? data.lipinskiHBA ?? 0),
    hbond_donors: Number(data.NumHBD ?? data.lipinskiHBD ?? 0),
    rotatable_bonds: Number(data.NumRotatableBonds ?? 0),
    aromatic_rings: Number(data.NumAromaticRings ?? 0),
  };
}
