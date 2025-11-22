# 数据库迁移脚本

这个目录包含所有数据库迁移脚本，用于更新数据库结构。

## 迁移脚本命名规范

格式：`{序号}_{描述}.py`

例如：
- `000_add_indexes.py` - 添加索引
- `001_add_result_data.py` - 添加 result_data 字段

## 如何运行迁移

### 运行所有迁移
```bash
python backend/migrations/run_migrations.py
```

### 运行特定迁移
```bash
python backend/migrations/001_add_result_data.py
```

## 迁移历史

| 序号 | 文件名 | 描述 | 日期 |
|------|--------|------|------|
| 000 | add_indexes.py | 为 history 表添加性能优化索引 | 2024 |
| 001 | add_result_data.py | 为 history 表添加 result_data 字段保存完整分析结果 | 2024 |

## 注意事项

1. 迁移脚本应该是幂等的（可以多次运行而不会出错）
2. 每个迁移脚本都会检查是否已经应用过
3. 不要删除已经运行过的迁移脚本
4. 新的迁移脚本应该使用递增的序号
