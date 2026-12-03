# Rust · ДЗ 02 · Карточка товара

## Код

### `src/main.rs`

```rust
enum ProductStatus {
    Available,
    Reserved,
    SoldOut,
}

struct Product {
    title: String,
    price: u32,
    status: ProductStatus,
}

fn print_product(product: &Product) {
    let status_text: &str = match product.status {
        ProductStatus::Available => "В наличии",
        ProductStatus::Reserved => "Отложен",
        ProductStatus::SoldOut => "Закончился",
    };

    println!("Название: {}", product.title);
    println!("Цена: {} руб.", product.price);
    println!("Статус: {}", status_text);
}

fn main() {
    let product: Product = Product {
        title: String::from("Тетрадь"),
        price: 80,
        status: ProductStatus::Reserved,
    };

    print_product(&product);
}
```

## Результат запуска

Статус `Reserved`:

```
Название: Тетрадь
Цена: 80 руб.
Статус: Отложен
```