-- 验证2025年12月27日的配置数据
SELECT
    JLnumber,
    dvc,
    date,
    StartTime,
    EndTime,
    PZG,
    JiaoLiao_Weight,
    JiaoLiao_Time,
    StartWeight,
    XJY,
    jrj_name,
    plTime,
    pzcs
FROM jrj_px
WHERE date = '2025-12-27'
ORDER BY StartTime, dvc;
