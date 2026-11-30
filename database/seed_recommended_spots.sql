-- 为 attractions 表补充推荐打卡点字段并填入网络攻略高频打卡机位
-- 执行方式：docker compose exec -T mysql mysql -uroot -proot_change_me jingcaixing < database/seed_recommended_spots.sql
SET NAMES utf8mb4;
USE jingcaixing;

ALTER TABLE attractions ADD COLUMN recommended_spots VARCHAR(255) NULL;

UPDATE attractions SET recommended_spots = '太和殿广场、东华门角楼倒影、延禧宫、神武门外景山俯瞰机位' WHERE name LIKE '%故宫%';
UPDATE attractions SET recommended_spots = '金水桥畔、人民英雄纪念碑中轴线、天安门城楼前' WHERE name LIKE '%天安门%';
UPDATE attractions SET recommended_spots = '万春亭俯瞰紫禁城全景、观妙亭古今同框机位、日落琉璃瓦' WHERE name LIKE '%景山%';
UPDATE attractions SET recommended_spots = '祈年殿南侧汉白玉丹陛桥、古树林红墙长廊、回音壁' WHERE name LIKE '%天坛%';
UPDATE attractions SET recommended_spots = '佛香阁俯瞰昆明湖、十七孔桥（金光穿洞/夕阳剪影）、长廊彩绘' WHERE name LIKE '%颐和园%';
UPDATE attractions SET recommended_spots = '西洋楼大水法遗址石雕残柱、绮春园湖边垂柳' WHERE name LIKE '%圆明园%';
UPDATE attractions SET recommended_spots = '西洋门、秘云洞“福”字碑、大戏楼、府邸连廊' WHERE name LIKE '%恭王府%';
UPDATE attractions SET recommended_spots = '琼华岛白塔、五龙亭夕阳倒影、太液池游船' WHERE name LIKE '%北海%';
UPDATE attractions SET recommended_spots = '昭泰门银杏大道、红墙黄瓦、周边五道营胡同' WHERE name LIKE '%雍和宫%';
UPDATE attractions SET recommended_spots = '香炉峰（鬼见愁）俯瞰全城、眼镜湖与半山亭台红叶' WHERE name LIKE '%香山%';
UPDATE attractions SET recommended_spots = '雨儿胡同/帽儿胡同/菊儿胡同青砖灰瓦与门墩' WHERE name LIKE '%南锣鼓巷%';
UPDATE attractions SET recommended_spots = '北八楼（好汉坡）制高点、北四楼至北五楼陡坡' WHERE name LIKE '%八达岭%';
UPDATE attractions SET recommended_spots = '南园仰山顶远眺鸟巢、奥海湖畔芦苇荡与草坪夕阳' WHERE name LIKE '%奥林匹克森林公园%';
UPDATE attractions SET recommended_spots = '夜幕红灯笼长街天桥机位、麻辣小龙虾/炭烤牛蛙夜宵打卡' WHERE name LIKE '%簋街%';
