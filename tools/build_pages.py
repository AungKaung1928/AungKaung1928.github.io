"""Builds projects/*.html (one short page per project) and projects/index.html.

Each page: title, data label, visual, problem / approach / result, one table,
limits, how to reproduce, repository links. English and Japanese twins.
The full technical depth lives in each repository README.

    python3 tools/build_pages.py      # rewrites the pages in place
"""
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GH = "https://github.com/AungKaung1928/"

P = [
    dict(
        slug="camera-lidar", title="Camera-LiDAR Calibration Check", ja="カメラ-LiDARキャリブレーション検査",
        tag=("Public real-world data · KITTI", "公開実データ · KITTI"), repos=["camera-lidar-perception"],
        figs=[("calib-yaw.webp", 792, 375, "calib-yaw-still.webp", "One KITTI frame: LiDAR points projected with the true calibration, then with 1 and 2 degrees of yaw error"),
              ("calib-sensitivity.webp", 1100, 770, None, "Pixel shift of projected LiDAR points per injected error and depth")],
        intro=("Measured on real KITTI raw data: drive 0005, all 154 frames, Velodyne HDL-64E projected into camera 2.",
               "実データKITTI rawで計測：drive 0005の全154フレーム、Velodyne HDL-64Eをカメラ2へ投影。"),
        par=[("Fusion degrades silently when the LiDAR-to-camera calibration drifts. How large an error matters, and can the data reveal it without labels?",
              "LiDAR-カメラ間のキャリブレーションがずれると、融合は気づかないうちに劣化する。どの程度の誤差が問題になり、ラベルなしでデータから検出できるか。"),
             ("Inject one known error per axis, project every LiDAR point with the true and the perturbed calibration, and measure the pixel shift. A label-free edge score compares LiDAR depth edges with image edges.",
              "軸ごとに既知の誤差を1つ加え、正しいキャリブレーションと誤差入りで全LiDAR点を投影し、ピクセルのずれを計測。ラベル不要のエッジスコアでLiDARの深度エッジと画像エッジを比較。"),
             ("1° of yaw moves projected points 14.3–15.6 px out to 40 m. The edge check flags +1° / −1° of yaw in 100 % / 95 % of frames, but +1° / −1° of pitch in 93 % / 44 %: a pitch error in one direction goes unnoticed.",
              "ヨー角1°で40 mまでの投影点は14.3〜15.6 pxずれる。エッジ検査はヨー角+1° / −1°を100 % / 95 %のフレームで検出するが、ピッチ角+1° / −1°は93 % / 44 %で、片方向のずれは見逃す。")],
        table=(("error", "誤差"), ("shift < 10 m (px)", "ずれ < 10 m (px)"), ("shift 20–40 m (px)", "ずれ 20〜40 m (px)"), ("frames flagged (+ / −)", "検出フレーム (+ / −)")),
        rows=[("yaw ±1°", "15.5–15.6", "14.3–14.4", "100 % / 95 %"), ("pitch ±1°", "13.1", "12.6", "93 % / 44 %"), ("roll ±1°", "6.1", "3.9", "71 % / 72 %"),
              ("tx ±10 cm", "9.8", "2.7", "100 % / 88 %"), ("ty ±10 cm", "9.6–9.8", "2.7", "49 % / 92 %")],
        limits=[("The edge check is weaker elsewhere: on three other moving drives at least one 1° error goes unnoticed in 85–94 % of frames, and three attempted repairs failed the rules written before they were scored there. As a calibration estimator the edge score recovers yaw within 0.11° on 3 of 5 drives, pitch on only 2 of 5; all three pre-registered held-out drives fail in pitch.",
                 "エッジ検査は他の走行では弱く、移動中の別の3走行では85〜94 %のフレームで1°の誤差を少なくとも1つ見逃し、改善案を3つ試したが、いずれも採点前に決めた合格基準に届かなかった。キャリブレーション推定器としては、ヨー角は5走行中3で0.11°以内に回復するが、ピッチ角は5中2のみ。事前登録したホールドアウト3走行はすべてピッチ角で失敗。"),
                ("One public dataset and one camera; no own hardware.", "公開データセット1つ、カメラ1台のみ。自前のハードウェアなし。")],
        run="""git clone https://github.com/AungKaung1928/camera-lidar-perception && cd camera-lidar-perception
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./verify.sh                                  # unit tests, no data needed
scripts/download_kitti.sh data/kitti         # 646 MB, sha256-checked""",
    ),
    dict(
        slug="tf-explorer", title="TF Transform Explorer", ja="TF Transform Explorer",
        tag=("Simulation · ROS 2 + Gazebo", "シミュレーション · ROS 2 + Gazebo"), repos=["TF-Transform-Explorer"],
        figs=[("tf-tree.svg", 860, 548, None, "TF tree: map, odom, base_footprint, base_link and the sensor frames")],
        intro=("ROS 2 Humble package for a TurtleBot3 Burger in Gazebo Harmonic. One launch file starts all of it except the keepout plugin, which is off by default.",
               "Gazebo Harmonic上のTurtleBot3 Burger向けROS 2 Humbleパッケージ。launchファイル1つで、標準では無効のkeepoutプラグイン以外のすべてが起動。"),
        par=[("A navigation stack fails quietly when a transform goes stale or wrong. TF health should be data you can read, not a guess from RViz.",
              "transformが古くなったり誤ったりすると、ナビゲーションは静かに失敗する。TFの健全性はRVizで推測するものではなく、読めるデータであるべき。"),
             ("SLAM and a Nav2 patrol of random goals, a C++ TF anomaly detector that publishes its own TFDiagnostics message, and a custom Nav2 keepout costmap plugin.",
              "SLAMとランダムゴールのNav2巡回、独自のTFDiagnosticsメッセージを出すC++のTF異常検知、自作のNav2 keepout costmapプラグイン。"),
             ("12 patrol goals reached in two 50 s windows, 0 aborts. The three key transforms all report healthy.",
              "50 sの計測2回で巡回ゴール12か所に到達、中断0回。主要な3つのtransformはすべて正常。")],
        table=(("signal", "信号"), ("value", "値")),
        rows=[("/scan", "4.5–4.8 Hz (5 Hz configured)"), ("/odom", "25–27 Hz"), ("/cmd_vel", "20.0 Hz"),
              ("patrol", "12 goals, 0 aborts"), ("/tf_diagnostics", "map → odom, odom → base_link, map → base_link healthy")],
        limits=[("Simulation only: Gazebo Harmonic on a laptop without a discrete GPU, two runs of about 2 min.",
                 "シミュレーションのみ：dGPUなしのノートPC上のGazebo Harmonic、約2分の計測を2回。"),
                ("The patrol numbers are an observation from two windows, not a long soak test.",
                 "巡回の数値は2回の計測窓での観測で、長時間の耐久試験ではない。"),
                ("Measured before the Nav2 acceleration limit was lowered from 2.5 to 1.0 m/s² to match the simulated base; not measured again since.",
                 "Nav2の加速度上限を、シミュレーションの台車に合わせて2.5から1.0 m/s²へ下げる前の計測。その後の再計測はしていない。")],
        run="""mkdir -p ~/tf_explorer_ws/src && cd ~/tf_explorer_ws/src
git clone https://github.com/AungKaung1928/TF-Transform-Explorer.git tf_explorer
cd ~/tf_explorer_ws && colcon build --symlink-install --packages-select tf_explorer
source install/setup.bash && ros2 launch tf_explorer tf_explorer.launch.py""",
    ),
    dict(
        slug="so-arm100", title="SO-ARM100: One Arm, Three Ways to Learn", ja="SO-ARM100：1本のアーム、3通りの学習",
        tag=("Simulation · MuJoCo", "シミュレーション · MuJoCo"), repos=["so-arm100-il", "so-arm100-sim", "so-arm100-rl", "so-arm100-vla"],
        links=[("https://www.kaggle.com/code/kaugmyat/one-action-or-twenty-action-chunking", "Kaggle notebook: one action or twenty?", "Kaggleノートブック：1アクションか20アクションか")],
        figs=[("so-arm100-lift.webp", 768, 480, "so-arm100.webp", "SO-ARM100 in MuJoCo: the ACT-style policy grasps the red cube and lifts it (one test episode)"),
              ("il-scaling.webp", 728, 468, None, "Lift success against the number of demonstrations for the state, image and ACT-style models")],
        intro=("The low-cost 5-DOF SO-ARM100 in MuJoCo. One shared bench (tasks, physics shifts, success rule) under three learners: imitation, PPO and a language-conditioned policy.",
               "低価格な5自由度アームSO-ARM100をMuJoCoで。共通ベンチ1つ（タスク、物理の変化、成功判定）の上で、模倣学習・PPO・言語条件付き方策の3つを比較。"),
        par=[("Results from different learners compare only on one bench with one success rule per task, plus held-out physics. PPO gets 100 episodes × 5 evaluation seeds per cell, the table below 100 × 4 (one seed reused demo scenes), the average over 16 training seeds 25 × 4, the language policy 20 × 3 or 4.",
              "異なる学習法の結果は、同じベンチ・タスクごとに同じ成功判定でのみ比較できる。さらにホールドアウトの物理条件でも試す。1セルあたりPPOは100エピソード × 5評価シード、下の表は100 × 4（1つはデモと同じ場面だったため除外）、学習シード16個の平均は25 × 4、言語方策は20 × 3または4。"),
             ("Imitation from 200 scripted demos (BC, DAgger, ACT-style action chunking); PPO with domain randomisation; a small language-conditioned policy tested on unseen paraphrases.",
              "スクリプト化した200デモからの模倣（BC、DAgger、ACT方式のaction chunking）、ドメインランダム化付きPPO、未知の言い換えで試す小さな言語条件付き方策。"),
             ("Same network, 16 training seeds: chunks of 20 actions, with overlapping predictions averaged, lift the cube 0.48 of the time on average, single actions 0.10; the two effects were not tested apart. 10 of the 16 chunked runs reach 0.63 to 0.87, the other 6 stay at 0.32 or below. With the same amount of training, 4 training seeds show no effect of a DR fine-tune on PPO's held-out drop (0.108 without, 0.050 with).",
              "同じネットワーク、学習シード16個の平均で、20アクションのチャンク（重なる予測の平均あり）は0.48、1アクションは0.10の割合でキューブを持ち上げた。チャンクと平均の効果は分けて調べていない。チャンク方式の16回のうち10回は0.63〜0.87、残り6回は0.32以下。学習量をそろえた学習シード4個の比較では、DR ファインチューニングがPPOのホールドアウト低下に与える効果は示せなかった（低下: なし0.108、あり0.050）。")],
        table=(("policy, lift from the camera", "方策（カメラ入力で持ち上げ）"), ("success", "成功率")),
        rows=[("scripted expert (ceiling)", "0.93 ± 0.02"), ("BC, single step", "0.06 ± 0.01"), ("DAgger, +100 relabelled rollouts", "0.12 ± 0.07"), ("ACT-style transformer, chunk of 20", "0.75 ± 0.03")],
        limits=[("One training seed per row, and the DAgger run also differs in training length; the 0.75 run is one of the better ones. In shorter 20-epoch runs at 200 demos the ACT-style model spans 0.08–0.60 across 6 seeds on new scenes.",
                 "各行の学習時の乱数シードは1つで、DAggerは学習の長さも異なる。0.75は良い方の結果。より短い20エポックの学習では、200デモのACT方式は新しいシーンで6シードの成功率が0.08〜0.60とばらつく。"),
                ("The figure above was scored on the scenes of the demonstrations. On new scenes the 20-epoch ACT-style curve is lower at every size: mean 0.06, 0.17, 0.22, 0.33, 0.38 for 10, 25, 50, 100, 200 demos, against 0.08, 0.24, 0.30, 0.41, 0.51 (6 training seeds per size).",
                 "上の図はデモと同じシーンで採点したもの。新しいシーンでは、20エポックのACT方式の曲線はどのデモ数でも低い：10、25、50、100、200デモで平均0.06、0.17、0.22、0.33、0.38、デモと同じシーンでは0.08、0.24、0.30、0.41、0.51（各デモ数で学習シード6つ）。"),
                ("The language policy is weak: 0.102 on seen instructions, 0.036 on held-out (task, colour) pairs. Most of the gap is the task mix: no held-out pair is a reach, the easiest task, and without reach the seen score is 0.044.",
                 "言語方策は弱い：既知の指示で0.102、ホールドアウトの（タスク、色）の組で0.036。差の大部分はタスクの構成による：ホールドアウトの組には最も易しいreachがなく、reachを除くと既知の指示でも0.044。"),
                ("Simulation only; transfer results are sim-to-sim.", "シミュレーションのみ。転移の結果はsim-to-sim。")],
        run="""git clone https://github.com/AungKaung1928/so-arm100-il && cd so-arm100-il
python3 -m venv .venv && . .venv/bin/activate
pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt && pip install -e ".[dev]"
python -m pytest tests             # 113 passed, 1 skipped, including a record-train-evaluate smoke""",
    ),
    dict(
        slug="mujoco-vecenv-cpp", title="Threaded C++ Simulation Backend", ja="スレッド化したC++シミュレーション環境",
        tag=("Simulation · C++17", "シミュレーション · C++17"), repos=["mujoco-vecenv-cpp"],
        figs=[("vecenv-8.webp", 1200, 600, None, "Eight Microduck environments after reset, one per worker thread")],
        intro=("The Microduck balance environment rewritten in C++17 threads, with a pybind11 drop-in so the Python PPO trainer runs on it unchanged.",
               "Microduckのバランス環境をC++17スレッドで書き直し、pybind11経由でPythonのPPO学習コードをそのまま動かせるようにした。"),
        par=[("Python training forks one process per environment; pipes and pickling cap throughput on an 8-thread laptop.",
              "Pythonの学習は環境ごとにプロセスをforkする。8スレッドのノートPCではパイプとpickleがスループットの上限になる。"),
             ("One process with a MuJoCo model and data per thread and shared buffers. Equality with the Python reference is proven first and tested on every commit; speed is measured after.",
              "1プロセス、スレッドごとにMuJoCoのmodelとdata、共有バッファ。まずPython版との一致を証明し、毎コミットでテスト。速度はその後に計測。"),
             ("6,275 of 6,275 observations bit-identical, 1.93× the Python env-steps/s at 8 workers.",
              "観測値 6,275 / 6,275がビット単位で一致。8ワーカーでPython比1.93倍のenv-steps/s。")],
        table=(("metric", "指標"), ("C++ threads", "C++スレッド"), ("Python processes", "Pythonプロセス")),
        rows=[("env-steps/s, 8 workers", "12,327", "6,385"), ("PPO 50M steps, wall clock", "3.1–3.2 h", "3.8–4.4 h"), ("PPO return of 500, 3 seeds", "339.4 ± 2.3", "348.1 ± 8.1")],
        limits=[("Faster training, not a better policy.", "学習が速くなるだけで、方策が良くなるわけではない。"),
                ("The timing reference drifted during both speed runs (1.93× and 2.04×): read it as about 2×.",
                 "速度計測は2回とも（1.93倍と2.04倍）、基準の計測値が途中で変動した。約2倍と読むこと。"),
                ("Speed and training times were measured before 2026-12-31, when step() got a lock for a safe close() and began to pass on exceptions. Old and new code side by side on 2027-01-01 show no speed difference on 1, 2 and 4 threads (on 4 threads a cost of up to 9 % is not ruled out); 8 threads and the training times were not measured again.",
                 "速度と学習時間は2026-12-31より前の計測。この日、close()を安全にするロックと例外の受け渡しをstep()に追加した。2027-01-01に新旧のコードを並べて測り、1、2、4スレッドでは速度の差は見られなかった（4スレッドでは最大9 %の低下を否定できない）。8スレッドと学習時間は再計測していない。"),
                ("The C++ runs trained with an older reward whose joint-velocity penalty was 21× weaker, so the return row compares two rewards as well as two backends; the weight is fixed, a retrain is pending.",
                 "C++側の学習は、関節速度ペナルティがPython側の21分の1だった古い報酬で行った。returnの行は環境の違いだけでなく報酬の違いも含む比較。重みは修正済み、再学習は未実施。")],
        run=None,
    ),
    dict(
        slug="clutter-detect", title="Tabletop Object Detector", ja="卓上物体検出器",
        tag=("Simulation · rendered images", "シミュレーション · レンダリング画像"), repos=["mujoco-clutter-detect"],
        figs=[("clutter-card.webp", 682, 333, None, "Detections on validation images: dashed white ground truth, solid coloured predictions")],
        intro=("Boxes, cylinders and spheres on a simulated tabletop, found and named by a 381k-parameter anchor-free CNN, then quantised to INT8 for one CPU thread.",
               "シミュレーション上の卓上の箱・円柱・球を、381kパラメータのanchor-free CNNで検出・分類し、CPU 1スレッド向けにINT8量子化。"),
        par=[("Is a learned detector worth it over a fitted classical pipeline, and can it run on a small CPU budget?",
              "調整済みの古典パイプラインに対して学習型検出器を使う価値はあるか。小さなCPU予算で動くか。"),
             ("A hand-written mAP metric with tests first, a classical background-subtraction baseline, then a CNN trained on domain-randomised renders and exported through ONNX Runtime.",
              "まずテスト付きで自作したmAP指標、古典的な背景差分のベースライン、次にドメインランダム化したレンダリング画像で学習したCNNをONNX Runtimeでエクスポート。"),
             ("0.91 mAP@[.5:.95] vs 0.53 for the classical pipeline. Static INT8 runs in 1.38 ms on one thread for a 0.001 mAP loss.",
              "mAP@[.5:.95] 0.91、古典パイプラインは0.53。静的INT8は1スレッド1.38 ms、mAPの低下は0.001。")],
        table=(("model", "モデル"), ("mAP@[.5:.95]", "mAP@[.5:.95]"), ("model ms, 1 thread", "モデルのms（1スレッド）")),
        rows=[("classical pipeline", "0.532", "—"), ("FP32, ONNX Runtime", "0.911", "3.57"), ("INT8 static", "0.910", "1.38"), ("pruned 50 % + INT8", "0.841", "1.25")],
        limits=[("Speed against the classical pipeline, timed together with decoding included: INT8 is 6–10 % slower in Python and 0.5–7.8 % faster in C++.",
                 "古典パイプラインとの速度比較（同じセッションで計測、デコード込み）：INT8はPythonで6〜10 %遅く、C++で0.5〜7.8 %速い。"),
                ("Rendered data only: 50 real photos (HOPE) give mAP 0.0063, 0.0151 after textured training. Not usable yet.",
                 "レンダリング画像のみ：実写真50枚（HOPE）でmAP 0.0063、テクスチャ学習で0.0151。実用不可。"),
                ("One training seed.", "学習時の乱数シードは1つ。")],
        run="""git clone https://github.com/AungKaung1928/mujoco-clutter-detect && cd mujoco-clutter-detect
python3 -m venv .venv && . .venv/bin/activate
pip install --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple -r requirements.txt
./verify.sh                 # metric, encoding and INT8 checks, under a minute""",
    ),
    dict(
        slug="robot-demo-audit", title="Robot Demo Audit", ja="ロボットデモの監査",
        tag=("Public real-robot data · LeRobot", "公開実機データ · LeRobot"), repos=["robot-demo-audit"],
        links=[("https://www.kaggle.com/code/kaugmyat/how-good-are-your-robot-demonstrations", "Kaggle notebook", "Kaggleノートブック")],
        figs=[("audit-card.webp", 768, 480, None, "Frames from flagged stacking episodes: the gripper never moves"),
              ("audit-dose.webp", 1050, 540, None, "Held-out policy error against the share of damaged demos: lag raises it, idle padding stays in the noise band")],
        intro=("Finds bad demonstrations in three public SO-100/SO-101 datasets from the parquet alone, without decoding video, then measures whether they hurt a policy.",
               "公開SO-100/SO-101データセット3つの不良デモを、動画をデコードせずparquetだけで見つけ、方策への影響を計測。"),
        par=[("Imitation learning trusts its demos. Stubs, idle episodes and command lag hide in public datasets.",
              "模倣学習はデモを信じる。公開データセットには短すぎるエピソード、止まったままのエピソード、指令の遅れが紛れている。"),
             ("Flag episodes shorter than 30 frames or idle for more than half their length, estimate command-to-joint lag per episode, then drop or corrupt demos and measure held-out policy error.",
              "30フレーム未満または半分以上静止しているエピソードを検出し、エピソードごとに指令から関節までの遅れを推定。その後デモを除外・破損させ、ホールドアウトでの方策誤差を計測。"),
             ("5 of 156 episodes flagged, all in one dataset. The arm follows its commands 3.4–4.0 frames late. In offline tests, dropping the 5 did not help: prediction error got 0.3 % worse for a linear policy and did not clearly change for a nonlinear one; a 5-frame lag in a fifth of the demos made it 10–16 % worse.",
              "156エピソード中5を検出、すべて1つのデータセット。アームは指令から3.4〜4.0フレーム遅れて追従。オフライン評価では、5つを除外しても予測誤差は改善せず（線形方策では0.3 %悪化、非線形方策では明確な変化なし）、デモの5分の1に5フレームの遅れを入れると10〜16 %悪化。")],
        table=(("dataset", "データセット"), ("episodes", "エピソード"), ("lag (frames)", "遅れ（フレーム）"), ("flagged", "検出")),
        rows=[("svla_so100_pickplace", "50", "3", "0"), ("svla_so100_stacking", "56", "4", "5"), ("svla_so101_pickplace", "50", "4", "0")],
        limits=[("Offline action error of linear, random-feature and small-CNN policies only; no ACT or VLA training and no success rate on hardware.",
                 "線形・ランダム特徴・小型CNNの方策のオフライン行動誤差のみ。ACTやVLAの学習、実機での成功率はなし。")],
        run="""git clone https://github.com/AungKaung1928/robot-demo-audit && cd robot-demo-audit
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
curl -sL -o stacking.parquet https://huggingface.co/datasets/lerobot/svla_so100_stacking/resolve/main/data/chunk-000/file-000.parquet
.venv/bin/python audit.py stacking.parquet --name svla_so100_stacking""",
    ),
    dict(
        slug="microduck-rl", title="Microduck Balance Under Pushes", ja="Microduck：押される中でのバランス制御",
        tag=("Simulation · MuJoCo", "シミュレーション · MuJoCo"), repos=["microduck-rl"],
        figs=[("microduck.webp", 960, 600, None, "MuJoCo render of the Microduck biped standing")],
        intro=("PPO balance policy for the Microduck, an open-source 25 cm biped with 14 servos, trained in CPU MuJoCo on a laptop and tested under random pushes.",
               "オープンソースの25 cm・14サーボの二足ロボットMicroduckのバランス方策を、ノートPCのCPU MuJoCoでPPO学習し、ランダムに押して評価。"),
        par=[("The shipped PD controller holding the stand pose topples after 0.79 s. Can a learned policy stay up under repeated pushes?",
              "付属のPD制御で立ち姿勢を保つと0.79 sで倒れる。学習した方策は繰り返し押されても立っていられるか。"),
             ("PPO from scratch on a hand-written vector env, 50M steps, scored over 100 episodes × 5 seeds against the PD baseline, tested on held-out physics, exported to ONNX with C++ inference.",
              "自作のvector環境でPPOを50Mステップ学習。PD ベースラインと100エピソード × 5シードで比較、ホールドアウトの物理条件で検証、ONNXにエクスポートしてC++で推論。"),
             ("Return 344.8 ± 2.9 against 175.8 ± 0.2 for PD, of 500. Upright for 0.50 of the steps against 0.13.",
              "500点中344.8 ± 2.9、PDは175.8 ± 0.2。直立しているステップの割合は0.50、PDは0.13。")],
        table=(("method", "手法"), ("return of 500", "500点中のリターン")),
        rows=[("PD hold-pose", "175.8 ± 0.2"), ("PPO, 50M steps, seed 0", "344.8 ± 2.9"), ("PPO, 3 training seeds", "348.1 ± 8.1")],
        limits=[("Most pushes still tip it over: 2 s after a push it is upright in 17 % of cases (124 of 713), and once it left the upright band it did not come back within those 2 s.",
                 "押されるとほとんどの場合倒れる。押されてから2秒後に直立しているのは17 %（713回中124回）で、直立範囲から外れた後、その2秒以内に戻った例はない。"),
                ("The policy survives partly by crouching: median trunk height 5.9 cm.", "方策は一部しゃがむことで倒れずにいる：胴体の高さの中央値は5.9 cm。"),
                ("Domain randomisation made held-out physics worse (sim-to-sim). Getting up after a fall is not shown.",
                 "ドメインランダム化はホールドアウトの物理条件で悪化（sim-to-sim）。転倒後の起き上がりは未実証。")],
        run="""git clone https://github.com/AungKaung1928/microduck-rl && cd microduck-rl
python3 -m venv .venv && . .venv/bin/activate
pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu && pip install -r requirements.txt
./fetch_assets.sh && python3 test_env.py && python3 test_readme.py""",
    ),
    dict(
        slug="cube-pose-cnn", title="Cube Pose CNN", ja="立方体の姿勢推定CNN",
        tag=("Simulation · rendered images", "シミュレーション · レンダリング画像"), repos=["mujoco-cube-pose-cnn"],
        figs=[("cube-predictions.webp", 1024, 548, None, "Eight validation images: white outline ground truth, black outline prediction, error above each")],
        intro=("The planar pose (x, y, yaw) of a cube from one 128×128 MuJoCo render.", "128×128のMuJoCoレンダリング画像1枚から、立方体の平面姿勢（x, y, yaw）を推定。"),
        par=[("How far does a tiny network beat a calibrated classical baseline?", "小さなネットワークは、校正済みの古典ベースラインにどこまで勝てるか。"),
             ("OpenCV baselines first, including one calibrated scalar, then a 27k-parameter CNN with a soft-argmax head, exported to ONNX Runtime.",
              "まずOpenCVのベースライン（校正したスカラー1つを含む）、次にsoft-argmax headの27kパラメータCNNをONNX Runtimeでエクスポート。"),
             ("0.59 mm median error (mean of five training seeds, 0.51 to 0.68) against 0.76 mm for the calibrated OpenCV baseline, a 1.3x lead, 0.22 ms on one thread. One calibrated scalar closes most of the gap; the CNN is clearly better only in the worst yaw errors.",
              "誤差の中央値0.59 mm（学習シード5つの平均、0.51〜0.68）、校正済みOpenCVは0.76 mmで、差は1.3倍。1スレッドで0.22 ms。校正したスカラー1つで差の大部分が縮まり、CNNが明確に優れるのはヨー角の大きな誤差のみ。")],
        table=(("method", "手法"), ("parameters", "パラメータ"), ("median xy error", "xy誤差の中央値"), ("latency", "遅延")),
        rows=[("OpenCV, saturation", "0", "3.19 mm", "0.04 ms"), ("OpenCV + 1 calibrated scalar", "1", "0.76 mm", "0.04 ms"), ("CNN, soft-argmax, ONNX 1 thread", "27k", "0.59 mm", "0.22 ms")],
        limits=[("Rendered images only; the CNN table row is one of five training seeds.", "レンダリング画像のみ。表のCNNの行は、5つの学習シードのうちの1つ。")],
        run=None,
    ),
    dict(
        slug="ppo-from-scratch", title="PPO Against LQR", ja="PPO対LQR",
        tag=("Simulation · cart-pole", "シミュレーション · cart-pole"), repos=["ppo-from-scratch"],
        figs=[("ppo-ablation.webp", 1050, 420, None, "Steps to the return threshold per PPO ablation, median and IQR over 16 seeds")],
        intro=("PPO written from scratch on a hand-written cart-pole, measured against an LQR controller solved in closed form.",
               "自作のcart-pole上でゼロから書いたPPOを、閉形式で解いたLQR制御と比較。"),
        par=[("Both reach a perfect 500. What does the score hide?", "どちらも満点500に到達する。そのスコアは何を隠しているか。"),
             ("Sign-projected LQR as the zero-sample baseline, PPO ablations over 16 seeds, and a recovery-basin test with rising initial angular velocity.",
              "サンプル0のベースラインとして符号射影LQR、16シードでのPPO アブレーション、初期角速度を上げていく回復領域テスト。"),
             ("PPO spends 62,144 environment steps (median, 16 seeds), and its recovery basin is half the LQR's: 1.082 vs 2.169 rad/s.",
              "PPOは62,144 環境ステップ（16シードの中央値）を使い、回復領域はLQRの半分：1.082 vs 2.169 rad/s。")],
        table=(("method", "手法"), ("steps to threshold", "閾値までのステップ数"), ("seeds solved", "成功シード")),
        rows=[("LQR", "0", "—"), ("PPO baseline", "62,144", "16 / 16"), ("PPO, no ratio clipping", "≥ 140,736", "8 / 16"), ("PPO, continuous actions", "63,748", "16 / 16")],
        limits=[("A small system chosen on purpose: the point is the measurement, not the task.", "あえて小さな系を選んだ。目的はタスクではなく計測方法。")],
        run="""git clone https://github.com/AungKaung1928/ppo-from-scratch && cd ppo-from-scratch
python3 -m venv .venv && . .venv/bin/activate
pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu && pip install -r requirements.txt
python lqr.py && python ppo.py --seed 0     # ~11 s on an idle core""",
    ),
    dict(
        slug="moveit-pickplace", title="Panda Pick-and-Place", ja="Pandaピック＆プレース",
        tag=("Simulation · ROS 2 + MoveIt 2", "シミュレーション · ROS 2 + MoveIt 2"), repos=["moveit_pickplace_demo"],
        figs=[("moveit-backproject.svg", 760, 250, None, "Side view: the camera 0.8 m above the table and the ray from a pixel back to the ball on the table plane")],
        intro=("A ROS 2 Humble workspace where a Franka Panda clears seven red balls into a box using only what a simulated camera saw.",
               "Franka Pandaが、シミュレーション上のカメラに映ったものだけを頼りに7個の赤いボールを箱に移すROS 2 Humbleワークスペース。"),
        par=[("Pick-and-place demos often hard-code object poses. Here the arm may pick only what perception found and a validator approved.",
              "ピック＆プレースのデモは物体の位置をハードコードしがち。ここではアームは認識で見つかり、検証を通ったものしか掴めない。"),
             ("OpenCV finds the balls and back-projects pixels to table coordinates, a C++ node drops unreachable targets, and a state machine plans straight-line moves with MoveIt 2, with OMPL as fallback.",
              "OpenCVでボールを見つけてピクセルをテーブル座標へ逆投影、C++ノードが届かない目標を除外し、状態機械がMoveIt 2で直線移動を計画（OMPLはfallback）。"),
             ("7 of 7 balls placed on mock hardware, 12 nodes from one launch.", "mock hardware上で7個中7個を配置。launch 1つで12ノード。")],
        table=(("item", "項目"), ("value", "値")),
        rows=[("packages", "2 (Python + C++)"), ("nodes launched", "12"), ("balls placed", "7 of 7"), ("hardware", "none, ros2_control mock")],
        limits=[("Simulation and mock hardware only; the camera is synthetic.", "シミュレーションとmock hardwareのみ。カメラは合成画像。")],
        run=None,
    ),
    dict(
        slug="fleet-monitoring", title="Robot Fleet Monitoring", ja="ロボットフリート監視",
        tag=("Simulation · ROS 2 + Kafka", "シミュレーション · ROS 2 + Kafka"), repos=["fleet_monitoring_ws"],
        figs=[],
        flow=["Gazebo", "ROS 2", "Kafka", "QuestDB · PostgreSQL", "Grafana"],
        intro=("Simulated TurtleBot3 robots in Gazebo Harmonic stream odometry through Apache Kafka into QuestDB and PostgreSQL, shown in Grafana.",
               "Gazebo Harmonic上のTurtleBot3がodometryをApache Kafka経由でQuestDBとPostgreSQLへ送り、Grafanaで表示。"),
        par=[("An operator needs to know when a robot stops, without watching every robot.", "オペレーターは、全台を見張らなくてもロボットの停止に気づける必要がある。"),
             ("The fleet is one YAML file. One Kafka consumer stores every reading in QuestDB; another opens an alert in PostgreSQL when position variance drops below 0.001 m².",
              "フリートはYAMLファイル1つで定義。Kafka consumerの1つが全データをQuestDBに保存し、もう1つは位置の分散が0.001 m²未満になるとPostgreSQLにアラートを登録。"),
             ("On every push CI runs the chain from Kafka to both databases with a mock robot feed, without Gazebo, and checks 4 assertions; one smoke run wrote 369 rows in 25 s.",
              "CIはpushごとに、Gazeboを使わず模擬ロボットのデータでKafkaから2つのデータベースまでを動かし、4つのassertionで確認。smoke runの1回では25 sに369行を書き込んだ。")],
        table=(("item", "項目"), ("value", "値")),
        rows=[("robots", "3, defined in one file"), ("stuck rule", "variance < 0.001 m²"), ("CI assertions", "4 of 4 pass"), ("smoke run", "369 rows in 25 s")],
        limits=[("Simulation only.", "シミュレーションのみ。")],
        run=None,
    ),
]

HEAD = """<!DOCTYPE html>
<html lang="en" data-title-ja="{ja} — Aung Kaung Myat">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Aung Kaung Myat</title>
<meta name="description" content="{desc}">
<meta name="author" content="Aung Kaung Myat">
<link rel="canonical" href="https://aungkaung1928.github.io/projects/{slug}.html">
<meta property="og:type" content="article">
<meta property="og:url" content="https://aungkaung1928.github.io/projects/{slug}.html">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://aungkaung1928.github.io/img/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{title}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0c1118" media="(prefers-color-scheme: dark)">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='7' fill='%231d3f72'/><text x='16' y='22' font-family='monospace' font-size='16' font-weight='700' fill='%23fff' text-anchor='middle'>A</text></svg>">
<link rel="stylesheet" href="../style.css">
<script>
(function(d){{var l,t;try{{l=new URLSearchParams(location.search).get('lang')}}catch(e){{}}
try{{if(l)localStorage.setItem('lang',l);else l=localStorage.getItem('lang');t=localStorage.getItem('theme')}}catch(e){{}}
if(l==='ja'){{d.setAttribute('data-lang','ja');d.lang='ja'}}
if(t==='dark'||(!t&&matchMedia('(prefers-color-scheme: dark)').matches))d.classList.add('dark-mode')}})(document.documentElement);
</script>
</head>
<body class="page">
<a href="#main" class="skip-link"><span lang="en">Skip to content</span><span lang="ja">本文へ移動</span></a>
<div id="scroll-percentage" aria-hidden="true">0%</div>
<header>
  <div class="progress-track" aria-hidden="true"><div id="progress-bar"></div></div>
  <div class="container header-content">
    <a href="../index.html" class="brand">← Aung Kaung Myat</a>
    <a href="./" class="crumb"><span lang="en">All projects</span><span lang="ja">全プロジェクト</span></a>
    <div class="header-tools">
      <div class="lang-switch" role="group" aria-label="Language / 言語"><button type="button" id="lang-en" data-set-lang="en" aria-pressed="true">EN</button><button type="button" id="lang-ja" data-set-lang="ja" aria-pressed="false">日本語</button></div>
      <button id="theme-toggle" type="button" aria-label="Toggle dark mode" title="Light / dark"><svg class="sun-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="5"></circle><path d="M12 1v2M12 21v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1 12h2M21 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4"></path></svg><svg class="moon-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg></button>
    </div>
  </div>
</header>
<main id="main">
"""

FOOT = """</main>
<footer><div class="container footer-inner"><p>Aung Kaung Myat · <span lang="en">Robotics Software Engineer</span><span lang="ja">ロボティクスソフトウェアエンジニア</span></p><a href="../index.html"><span lang="en">Home</span><span lang="ja">ホーム</span> ↑</a></div></footer>
<script src="../script.js"></script>
</body>
</html>
"""


def tw(tag, en, ja, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} lang="en">{escape(en)}</{tag}>\n<{tag}{c} lang="ja">{escape(ja)}</{tag}>\n'


def span2(en, ja):
    return f'<span lang="en">{escape(en)}</span><span lang="ja">{escape(ja)}</span>'


def fig(src, w, h, still, alt, eager):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    img = f'<img src="../img/{src}" width="{w}" height="{h}" {load} decoding="async" alt="{escape(alt)}">'
    if still:
        img = f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="../img/{still}">{img}</picture>'
    light = " fig-light" if src.endswith(".svg") else ""
    return f'<figure class="page-fig{light}">{img}</figure>\n'


def page(p):
    labels = [("Problem", "課題"), ("Approach", "方法"), ("Result", "結果")]
    out = [HEAD.format(title=escape(p["title"]), ja=escape(p["ja"]), slug=p["slug"], og=p["slug"],
                       desc=escape(p["intro"][0]))]
    out.append('<article class="container page-body">\n')
    out.append(f'<p class="card-tag">{span2(*p["tag"])}</p>\n')
    out.append(f'<h1>{span2(p["title"], p["ja"])}</h1>\n' if p["title"] != p["ja"] else f'<h1>{escape(p["title"])}</h1>\n')
    out.append(tw("p", *p["intro"], cls="page-intro"))
    figs = p["figs"]
    if figs:
        out.append(fig(*figs[0], eager=True))
    elif p.get("flow"):
        out.append('<ol class="flow">' + "".join(f"<li>{escape(x)}</li>" for x in p["flow"]) + "</ol>\n")
    out.append('<dl class="par">\n')
    for (len_, lja), (en, ja) in zip(labels, p["par"]):
        out.append(f'<div><dt>{span2(len_, lja)}</dt><dd>{span2(en, ja)}</dd></div>\n')
    out.append("</dl>\n")
    out.append('<div class="table-wrap"><table>\n<thead><tr>' + "".join(f"<th>{span2(*h)}</th>" for h in p["table"]) + "</tr></thead>\n<tbody>\n")
    for r in p["rows"]:
        out.append("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in r) + "</tr>\n")
    out.append("</tbody></table></div>\n")
    for f in figs[1:]:
        out.append(fig(*f, eager=False))
    out.append(f'<h2>{span2("Limits", "限界")}</h2>\n<ul class="limits">\n')
    for en, ja in p["limits"]:
        out.append(f"<li>{span2(en, ja)}</li>\n")
    out.append("</ul>\n")
    out.append(f'<h2>{span2("Reproduce", "再現方法")}</h2>\n')
    if p["run"]:
        out.append(f'<pre><code>{escape(p["run"])}</code></pre>\n')
    out.append(f'<p class="page-note">{span2("Full results, tests and the quick start are in the repository README.", "詳細な結果、テスト、手順はリポジトリのREADMEにあります。")}</p>\n')
    out.append('<p class="card-links">' + "".join(f'<a href="{GH}{r}" target="_blank" rel="noopener">{r} ↗</a>' for r in p["repos"])
               + "".join(f' <a href="{u}" target="_blank" rel="noopener">{span2(en + " ↗", ja + " ↗")}</a>' for u, en, ja in p.get("links", [])) + "</p>\n")
    out.append("</article>\n")
    out.append(FOOT)
    return "".join(out)


def index():
    out = [HEAD.format(title="All projects", ja="全プロジェクト", slug="index", og="index",
                       desc="Every project with a short page: problem, approach, result, limits and how to reproduce.")]
    out.append('<article class="container page-body">\n<h1>' + span2("All projects", "全プロジェクト") + "</h1>\n")
    out.append(tw("p", "Each page: the problem, the approach, one result table, the limits and how to reproduce it.",
                  "各ページ：課題、方法、結果の表1つ、限界、再現方法。", cls="page-intro"))
    out.append('<ul class="line-list">\n')
    for p in P:
        out.append(f'<li><a href="{p["slug"]}.html">{escape(p["title"])}</a>{span2(*p["tag"])}'
                   f'<a class="gh" href="{GH}{p["repos"][0]}" target="_blank" rel="noopener">GitHub ↗</a></li>\n')
    out.append("</ul>\n")
    out.append('<h2>' + span2("More repositories", "その他のリポジトリ") + '</h2>\n<ul class="line-list">\n')
    for name, repo, en, ja in MORE:
        out.append(f'<li><a href="{GH}{repo}" target="_blank" rel="noopener">{escape(name)} ↗</a>{span2(en, ja)}</li>\n')
    out.append("</ul>\n")
    out.append('<h2 id="apps">' + span2("Learning apps", "学習アプリ") + '</h2>\n<ul class="line-list">\n')
    for name, url, repo, en, ja in APPS:
        out.append(f'<li><a href="{url}" target="_blank" rel="noopener">{escape(name)} ↗</a>{span2(en, ja)}'
                   f'<a class="gh" href="{GH}{repo}" target="_blank" rel="noopener">GitHub ↗</a></li>\n')
    out.append("</ul>\n</article>\n")
    out.append(FOOT)
    return "".join(out)


MORE = [
    ("SO-ARM100 World Model", "so-arm100-world-model", "Learned arm dynamics: 1-step error 1.78 mrad vs 2.85 for a linear model, in simulation.",
     "アームの動力学を学習：シミュレーションでの1ステップ誤差は1.78 mrad、線形モデルは2.85。"),
    ("SO-ARM100 RL", "so-arm100-rl", "PPO for the lift task with a domain-randomised fine-tune, scored on held-out physics. A reach-push-lift curriculum never got to lift.",
     "持ち上げタスクのPPOとドメインランダム化によるファインチューニング、ホールドアウトの物理条件で評価。reach→push→liftのカリキュラム学習はliftまで進まなかった。"),
    ("SO-ARM100 Language Policy (VLA)", "so-arm100-vla", "Language-conditioned policy, and SmolVLA fine-tuned on a Kaggle T4 GPU; still weak on unseen instructions and layouts.",
     "言語条件付き方策と、Kaggle T4 GPUでファインチューニングしたSmolVLA。未知の指示や配置ではまだ弱い。"),
    ("SO-ARM100 Sim Bench", "so-arm100-sim", "The shared MuJoCo tasks, scripted expert and evaluation protocol, plus system ID on public real SO-100 data.",
     "共通のMuJoCoタスク、スクリプト化した専門家、評価プロトコル。公開SO-100実データでのシステム同定も。"),
]

APPS = [
    ("Robotics 101", "https://robotics-101.vercel.app", "robotics-101", "51 chapters from zero to ROS 2, Nav2 and MoveIt. English, Japanese, Burmese.",
     "ゼロからROS 2、Nav2、MoveItまで全51章。英語・日本語・ビルマ語。"),
    ("Hello Physical AI", "https://hello-physical-ai.vercel.app", "hello-physical-ai", "How robots learn, in twelve chapters on one SO-ARM100 arm.",
     "1台のSO-ARM100アームで、ロボットの学び方を12章で。"),
    ("Robot Perception", "https://pixels-to-pose.vercel.app", "robot-perception", "From camera pixels to a scored pose, in thirteen chapters of measured numbers.",
     "カメラの画素から評価付きの姿勢まで、実測の数値でたどる13章。"),
    ("Photon to Torque", "https://photon-to-torque.vercel.app", "photon-to-torque", "One control tick from camera to motor.", "カメラからモーターまでの制御1周期。"),
    ("Demos to Policy", "https://demos-to-policy.vercel.app", "demos-to-policy", "How to read imitation-learning results.", "模倣学習の結果の読み方。"),
    ("Reward Is the Spec", "https://reward-is-the-spec.vercel.app", "reward-is-the-spec", "Designing a reward from measured term shares.", "計測した項の割合から報酬を設計。"),
]


if __name__ == "__main__":
    d = ROOT / "projects"
    for p in P:
        (d / f'{p["slug"]}.html').write_text(page(p), encoding="utf-8")
    (d / "index.html").write_text(index(), encoding="utf-8")
    print(f"wrote {len(P) + 1} pages")
