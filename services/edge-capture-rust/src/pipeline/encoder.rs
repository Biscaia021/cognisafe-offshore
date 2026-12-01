/// Sanitiza e projeta leituras brutas para o intervalo determinístico [-1.0, 1.0]
/// sem alocação dinâmica na heap (Zero-Allocation).
pub fn normalize_tensor(raw: [f32; 4]) -> [f32; 4] {
    let mut out = [0.0_f32; 4];
    for (i, &val) in raw.iter().enumerate() {
        if val.is_finite() {
            out[i] = val.clamp(-1.0, 1.0);
        } else {
            out[i] = 0.0;
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn deve_sanitizar_valores_infinitos_e_limitar_intervalo() {
        let corrupted = [f32::NAN, f32::INFINITY, -2.5, 0.42];
        let clean = normalize_tensor(corrupted);
        assert_eq!(clean, [0.0, 0.0, -1.0, 0.42]);
    }
}