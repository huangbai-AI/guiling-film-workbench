// 审片工作台数据模板：复制为 data.js 后按当次项目填入内容
window.STORYBOARD_DATA = {
  meta: {
    title: "《你的短片标题》",
    subtitle: "成片生成前故事分镜 · 自然段落切分 · 后期配乐审核台",
    logoText: "审",
    totalShots: 2,
    maxClipSeconds: 45,
    demoVideo: "demo_animatic.mp4", // 没有静态演示视频时留空 ""
    globalPromptHeader:
      "【全局设定】16:9 横屏，{seconds} 秒，真人实拍电影质感。开启原生声音生成：仅生成纯净中文旁白、角色同期对白与真实环境动作音效，全程无背景音乐（后期统一铺配乐）。严禁底部字幕或水印。"
  },

  // 角色与场景核心资产图（显示在“角色/场景资产”页签）
  assetsList: [
    {
      name: "@C01 主角（角色资产图）",
      file: "assets/char_scene/C01_hero_asset.jpg",
      desc: "左高清大脸特写＋右遮脸全身三视图，保持全片脸部与穿搭一致。"
    }
  ],

  // 推荐视频切分点：key 为 1-based 镜号，表示在该镜结束后切分
  defaultCuts: {
    1: {
      title: "切分点 1｜开场序幕结束 → 切入片头或下一场",
      reason: "按剧情自然停顿断开，不硬凑单段上限时长。",
      transition: "尾音落下 → 切入下一场",
      assets: ["@C01 主角"]
    }
  },

  // 分镜列表（对应图片路径默认读取 assets/frames_hd/shot_01.jpg 与 assets/frames_orig/orig_01.jpg）
  shots: [
    {
      id: 1,
      act: "第一幕 · 开场冲突",
      duration: 7,
      numberBadge: "开场定调",
      badgeType: "white", // white | red | empty
      desc: "简洁写清这一镜的画面、站位和关键动作。",
      line: "【旁白】这里填本镜逐字台词或旁白。",
      assets: ["@C01 主角"],
      prompt: "这里填本镜视频生成提示词，明确画面、运镜、原生人声与环境音效，注明无背景音乐。"
    },
    {
      id: 2,
      act: "第一幕 · 推进",
      duration: 8,
      numberBadge: "转折提示",
      badgeType: "red",
      desc: "简洁写清下一镜的变化。",
      line: "【角色对白】“这里填角色对白。”",
      assets: ["@C01 主角"],
      prompt: "这里填第 2 镜视频生成提示词。"
    }
  ],

  // 后期配乐方案
  bgmPlan: {
    corePrinciple:
      "多段独立生成的视频如果各自带随机配乐，调性和乐器会断开；因此视频生成时保持开启原生声音（只出人声与环境音效、不出配乐），后期在剪辑轨统一铺电影配乐并在关键爆点做静音留白。",
    tracks: [
      {
        id: "track_a",
        name: "试听轨 A｜主氛围配乐（60 秒）",
        file: "assets/bgm/bgm_a.mp3",
        bpm: "60 BPM",
        instruments: "独奏大提琴 + 稀疏钢琴",
        usage: "用于全片主情绪托底。"
      }
    ],
    options: [
      {
        id: "option_dual",
        recommended: true,
        title: "方案一（主推）：分情绪主题配乐 ＋ 关键转折静音留白",
        summary: "不同情绪段落用对应配乐做反差，在情绪爆点抽空音乐只留原生声音。"
      }
    ],
    timelineCues: [
      {
        segment: "第 1 段（镜 01–02）",
        music: "铺入【轨 A】低音量托底",
        dropCue: "关键反转处静音留白 2 秒。"
      }
    ]
  }
};
