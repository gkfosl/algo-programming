# Rust · ДЗ 01 · Температуры

## Код

### `src/main.rs`

```rust
mod lectures;
mod task;

use task::task_5::min_max;

fn main() {
    let temperatures: [i32; 5] = [4, -3, 0, 7, -3];

    let (min, max) = min_max(&temperatures);

    println!("Минимальная температура: {}", min);
    println!("Максимальная температура: {}", max);
}
```

### `src/task/task_5.rs`

```rust
pub fn min_max(values: &[i32; 5]) -> (i32, i32) {
    let mut min = values[0];
    let mut max = values[0];

    for i in 0..5 {
        if values[i] < min {
            min = values[i];
        }
        if values[i] > max {
            max = values[i];
        }
    }

    (min, max)
}
```

## Результаты запуска

### Исходный массив `[4, -3, 0, 7, -3]`

```
Минимальная температура: -3
Максимальная температура: 7
```

### Проверочный массив `[-8, -2, -7, -4, -6]`

```
Минимальная температура: -8
Максимальная температура: -2
```