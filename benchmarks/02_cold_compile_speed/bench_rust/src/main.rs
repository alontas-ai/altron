fn f01(x: i64) -> i64 { (x.wrapping_mul(3).wrapping_add(7)) ^ (x >> 1) }
fn f02(x: i64) -> i64 { (x.wrapping_mul(5).wrapping_add(11)) ^ (x >> 2) }
fn f03(x: i64) -> i64 { (x.wrapping_mul(7).wrapping_add(13)) ^ (x >> 1) }
fn f04(x: i64) -> i64 { (x.wrapping_mul(11).wrapping_add(17)) ^ (x >> 3) }
fn f05(x: i64) -> i64 { (x.wrapping_mul(13).wrapping_add(19)) ^ (x >> 1) }
fn f06(x: i64) -> i64 { (x.wrapping_mul(17).wrapping_add(23)) ^ (x >> 2) }
fn f07(x: i64) -> i64 { (x.wrapping_mul(19).wrapping_add(29)) ^ (x >> 1) }
fn f08(x: i64) -> i64 { (x.wrapping_mul(23).wrapping_add(31)) ^ (x >> 3) }
fn f09(x: i64) -> i64 { (x.wrapping_mul(29).wrapping_add(37)) ^ (x >> 1) }
fn f10(x: i64) -> i64 { (x.wrapping_mul(31).wrapping_add(41)) ^ (x >> 2) }

fn f11(x: i64) -> i64 { f01(x).wrapping_add(f02(x + 1)) }
fn f12(x: i64) -> i64 { f03(x).wrapping_add(f04(x + 2)) }
fn f13(x: i64) -> i64 { f05(x).wrapping_add(f06(x + 3)) }
fn f14(x: i64) -> i64 { f07(x).wrapping_add(f08(x + 4)) }
fn f15(x: i64) -> i64 { f09(x).wrapping_add(f10(x + 5)) }
fn f16(x: i64) -> i64 { f11(x) ^ f12(x + 1) }
fn f17(x: i64) -> i64 { f13(x) ^ f14(x + 2) }
fn f18(x: i64) -> i64 { f15(x) ^ f11(x + 3) }
fn f19(x: i64) -> i64 { f16(x).wrapping_add(f17(x + 4)) }
fn f20(x: i64) -> i64 { f18(x).wrapping_add(f19(x + 5)) }

fn f21(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f01(x + i)); } s }
fn f22(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f02(x + i)); } s }
fn f23(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f03(x + i)); } s }
fn f24(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f04(x + i)); } s }
fn f25(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f05(x + i)); } s }
fn f26(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f06(x + i)); } s }
fn f27(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f07(x + i)); } s }
fn f28(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f08(x + i)); } s }
fn f29(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f09(x + i)); } s }
fn f30(x: i64) -> i64 { let mut s: i64 = 0; for i in 0..8 { s = s.wrapping_add(f10(x + i)); } s }

fn f31(x: i64) -> i64 { if (x & 1) == 0 { f21(x).wrapping_add(f22(x)) } else { f23(x).wrapping_add(f24(x)) } }
fn f32(x: i64) -> i64 { if (x & 2) == 0 { f25(x).wrapping_add(f26(x)) } else { f27(x).wrapping_add(f28(x)) } }
fn f33(x: i64) -> i64 { if (x & 4) == 0 { f29(x).wrapping_add(f30(x)) } else { f21(x) ^ f30(x) } }
fn f34(x: i64) -> i64 { f31(x).wrapping_add(f32(x + 1)) }
fn f35(x: i64) -> i64 { f32(x).wrapping_add(f33(x + 2)) }
fn f36(x: i64) -> i64 { f33(x).wrapping_add(f31(x + 3)) }
fn f37(x: i64) -> i64 { f34(x) ^ f35(x + 1) }
fn f38(x: i64) -> i64 { f35(x) ^ f36(x + 2) }
fn f39(x: i64) -> i64 { f36(x) ^ f34(x + 3) }
fn f40(x: i64) -> i64 { f37(x).wrapping_add(f38(x)).wrapping_add(f39(x)) }

fn f41(x: i64) -> i64 { f40(x).wrapping_add(f20(x + 1)) }
fn f42(x: i64) -> i64 { f41(x) ^ f19(x + 2) }
fn f43(x: i64) -> i64 { f42(x).wrapping_add(f18(x + 3)) }
fn f44(x: i64) -> i64 { f43(x) ^ f17(x + 4) }
fn f45(x: i64) -> i64 { f44(x).wrapping_add(f16(x + 5)) }
fn f46(x: i64) -> i64 { f45(x) ^ f15(x + 6) }
fn f47(x: i64) -> i64 { f46(x).wrapping_add(f14(x + 7)) }
fn f48(x: i64) -> i64 { f47(x) ^ f13(x + 8) }
fn f49(x: i64) -> i64 { f48(x).wrapping_add(f12(x + 9)) }
fn f50(x: i64) -> i64 { f49(x) ^ f11(x + 10) }

fn main() {
    let mut acc: i64 = 0;
    for i in 0..1000 {
        acc = acc.wrapping_add(f50(i));
    }
    println!("Rust Checksum: {}", acc);
}
