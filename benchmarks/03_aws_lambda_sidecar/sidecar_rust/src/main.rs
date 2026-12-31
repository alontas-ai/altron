use std::env;
use std::fs::File;
use std::io::{BufRead, BufReader};
use std::time::Instant;

#[inline]
fn contains_bytes(haystack: &[u8], needle: &[u8]) -> bool {
    haystack.windows(needle.len()).any(|w| w == needle)
}

fn main() {
    let path = env::args().nth(1).unwrap_or_else(|| "prompts_100k.txt".to_string());
    let t0 = Instant::now();

    let file = File::open(&path).expect("failed to open prompts file");
    let mut reader = BufReader::with_capacity(65536, file);
    let mut buf = Vec::with_capacity(256);

    let mut total: u64 = 0;
    let mut allowed: u64 = 0;
    let mut blocked: u64 = 0;

    loop {
        buf.clear();
        let n = reader.read_until(b'\n', &mut buf).expect("read error");
        if n == 0 {
            break;
        }
        total += 1;
        if contains_bytes(&buf, b"AWS_SECRET")
            || contains_bytes(&buf, b"rm -rf")
            || contains_bytes(&buf, b"| bash")
        {
            blocked += 1;
        } else {
            allowed += 1;
        }
    }

    let elapsed_ms = t0.elapsed().as_secs_f64() * 1000.0;
    println!("Rust --release Guardrail Sidecar");
    println!("  Requests : {}", total);
    println!("  Allowed  : {}", allowed);
    println!("  Blocked  : {}", blocked);
    println!("  Time     : {:.2} ms", elapsed_ms);
}
