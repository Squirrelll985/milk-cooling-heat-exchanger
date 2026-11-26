# 牛奶冷却换热器计算与绘图

食品工程课堂算例。按给定工况和物性计算热负荷、有效温差与换热面积。

## 运行

~~~powershell
python -m pip install -r requirements.txt
python design_calc.py
python draw_pfd.py
python draw_assembly.py
python draw_temp.py
~~~

先生成 results.json，再生成流程图、温差图和装配示意的 PNG 与 PDF。绘图请安装支持简体中文的系统字体，例如微软雅黑。修改工况后可比较换热面积和温差，装配示意中的原尺寸应重新校核。
