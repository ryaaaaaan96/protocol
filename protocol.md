# 通讯协议存储逻辑设计

## 概述

本项目定义了一套 **可复用、可扩展的通讯协议配置存储模型**，用于管理物联网/工业网关场景下设备的数据采集、解析与转发规则。核心思想是将“数据是什么”、“数据怎么采”、“数据往哪发”拆分为三个独立维度的配置方案，再通过设备实例灵活组合，实现极致复用与模板化部署。

---

## 核心架构

```
┌─────────────────────────────┐
│  device_instance │  设备实例，只需选择三个方案 ID
└───┬─────────┬───────────────┘
    │         │           │
    ▼         ▼           ▼
┌──────┐ ┌──────────┐ ┌──────────────┐
│topic │ │collect   │ │transmit      │
│table │ │table     │ │table         │  方案模板（可复用）
└──┬───┘ └────┬─────┘ └──────┬───────┘
   │          │              │
   ▼          ▼              ▼
device     collect         transmit
_topic     _entry          _entry       条目（按协议分表）
   │          │              │
   ▼          ▼              ▼
point      协议子表        协议子表
_entry    (modbus...)     (mqtt...)
```

- **Topic 方案**：定义一组通信通道及数据点解析规则（每个数据点属于哪个 Topic，在报文中的偏移和类型）。
- **采集方案**：定义如何从现场设备获取数据（协议类型、寄存器地址、采样率等）。
- **转发方案**：定义如何将解析后的数据发送到外部系统（MQTT、Kafka 等协议的目标地址、QoS 等）。

三个方案互相独立，设备实例通过三个外键自由组合，实现“积木式”配置。

---

## 表结构

### 基础信息

| 表名 | 说明 |
|------|------|
| `device_instance` | 设备实例，绑定三种方案 |
| `topic_table` | Topic 方案定义 |
| `device_topic` | 方案下的具体 Topic 通道 |
| `point_entry` | 数据点解析规则（属于某个 Topic） |
| `collect_table` | 采集方案定义 |
| `collect_entry` | 采集条目（引用数据点 + 协议类型） |
| `transmit_table` | 转发方案定义 |
| `transmit_entry` | 转发条目（引用数据点 + 协议类型） |

### 协议子表（示例）

**采集协议**：`collect_modbus_rtu`、`collect_opcua` 等  
**转发协议**：`transmit_mqtt`、`transmit_kafka` 等  

每种协议独立建表，通过主键与对应的 `_entry` 表一对一关联，存储协议特有参数。

---

## 核心字段说明

### device_instance
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| name | VARCHAR | 设备名称 |
| softid | INT | 逻辑编号 |
| topic_table_id | INT FK | 使用的 Topic 方案 |
| collect_table_id | INT FK | 使用的采集方案 |
| transmit_table_id | INT FK | 使用的转发方案 |

### point_entry
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| topic_id | INT FK→device_topic.id | 所属 Topic 通道 |
| name | VARCHAR | 数据点名称 |
| offset | INT | 报文字节偏移 |
| data_type | VARCHAR | 数据类型（U16, FLOAT 等） |
| add_flag | BOOL | 是否启用 |

### collect_entry / transmit_entry
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| table_id | INT FK | 所属方案 |
| point_entry_id | INT FK | 关联数据点 |
| protocol | VARCHAR | 协议标识（modbusRTU, mqtt 等） |
| enabled | BOOL | 是否启用 |

协议子表通过 `collect_entry_id` 或 `transmit_entry_id` 与对应条目一对一关联，字段完全由协议决定。

---

## 配置示例（JSON 视图）

以下是将数据库表映射为直观 JSON 的配置示例（非存储格式，便于理解）：

```json
{
  "device_instance": {
    "name": "DSP1",
    "softid": 1,
    "topic_table_id": 1,
    "collect_table_id": 1,
    "transmit_table_id": 1
  },

  "topic_table": {
    "id": 1,
    "name": "dsp通用点表",
    "topics": [
      { "id": 11, "name": "quick data", "prio": 1,
        "points": [
          { "name": "data1", "offset": 0, "type": "U16" },
          { "name": "data2", "offset": 2, "type": "U16" }
        ]
      }
    ]
  },

  "collect_table": {
    "id": 1,
    "name": "dsp通用采集",
    "entries": [
      {
        "point_name": "data1",
        "protocol": "modbusRTU",
        "params": { "slave_id": 1, "function_code": 3, "register_address": 40001 }
      }
    ]
  },

  "transmit_table": {
    "id": 1,
    "name": "dsp1转发",
    "entries": [
      {
        "point_name": "data1",
        "protocol": "mqtt",
        "params": { "topic": "/dsp1/temp", "qos": 1 }
      }
    ]
  }
}
```

**复用场景**：  
- 8 台 DSP 设备可共用同一个 `topic_table` 和 `collect_table`。  
- 每台设备只需创建独立的 `transmit_table`（定义各自的 MQTT 主题）。  
- 设备实例仅需三个 ID 即可完成配置。

---

## 设计原则

1. **高内聚低耦合**：解析规则、采集、转发相互独立，可分别维护。
2. **模板化复用**：方案级共享，避免重复配置，尤其适合批量同构设备。
3. **协议扩展零侵入**：新增协议只需增加对应的子表，不影响现有表结构。
4. **强类型约束**：各协议特有字段可设 NOT NULL 等数据库约束，保证数据完整性。
5. **组合优于继承**：设备通过选择三个方案自由拼装行为，比类继承更灵活。

---

## 适用场景

- 工业网关 / 边缘计算节点，需要对接多种 PLC、仪表协议。  
- 大量同型号设备需要统一采集但差异化转发（如每台设备上报至不同 MQTT 主题）。  
- 配置需要模板化部署，支持一键切换采集或转发策略。

---

## 后续扩展

- 可增加方案版本管理，支持灰度升级。  
- 可引入运行时状态表，记录采集状态、错误计数等。  
- 支持通过 Web 界面拖拽组合方案，生成设备配置。  