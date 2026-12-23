# sql-funnel-lab

Zero-dependency **Data / Product Analytics** lab computing multi-step conversion funnels in SQLite and running exact two-proportion A/B significance z-tests (`math.erfc`).

## Measured Result (`seed=42`, `1,000` users per arm, synthetic)

- Control: `125 / 1000` purchases (`12.5%`)
- Variant B: `173 / 1000` purchases (`17.3%`)
- Relative lift: **`+38.4%`** · `z = 3.014` · `p = 0.00258` (`significant_0_05 = true`)

## Run & Test

```bash
python -m unittest discover -s tests -v
python src/funnel.py
```

## License

MIT License — see [LICENSE](LICENSE).
