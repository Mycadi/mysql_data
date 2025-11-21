
## MYSQL DATA 使用方法

- **请求URL**: `python mysql.py --host 127.0.0.1 --port 3306 --user root --password **** --database test --source-table a --target-table a_new --id-table a_id --batch-size 10  --log-level INFO`

## 文件说明

### 1. Python版本 (`mysql.py`)

该程序主要解决mysql大表无法正常查询，无法正常迁移。通过拆分数据循环插入解决mysql大表难迁移问题。


## 归档
 ALTER TABLE $table_name ENGINE_ATTRIBUTE='{"OSS":"Y"}';
 ALTER TABLE $table_name ENGINE_ATTRIBUTE='{"OSS":"N"}';


## 一些查询语句


- **统计表数据总数**: `SELECT COUNT(1) FROM t_shop_dishes_id `

- **统计表数据总数加上时间戳**: `SELECT COUNT(1) FROM t_shop_dishes WHERE create_time >= '2025-10-20' `

- **统计表数据总数加上时间戳取id插入新表**

`INSERT IGNORE INTO t_shop_dishes_id (id) 
SELECT id 
FROM t_shop_dishes
WHERE create_time >= '2025-10-20';`


- **去重对比**
`SELECT id FROM t_shop_dishes_id
EXCEPT
SELECT id FROM t_shop_dishes_id_old;`