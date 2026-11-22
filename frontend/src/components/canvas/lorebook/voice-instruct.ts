/**
 * 把角色的声音风格整理成 Qwen3-TTS VoiceDesign 的音色描述。
 *
 * 官方示例按十二个维度描述声音：性别、音高、语速、音量、年龄、清晰度、流畅度、口音、
 * 质感、情绪、语调、性格。角色的 voice_style 只写了其中几项，其余维度按中性默认值补齐，
 * 避免把一句不到十个字的台词风格直接丢给模型——那种描述缺性别、缺技术项，出片音色不稳定。
 *
 * 纯函数：只读文本，不碰网络与存储。
 */

const FEMALE_MARKERS = [
  "少女",
  "女性",
  "女子",
  "女孩",
  "姑娘",
  "女人",
  "女声",
  "姐姐",
  "妹妹",
  "母亲",
  "妈妈",
  "阿姨",
  "婆婆",
  "老太",
  "老妇",
  "女侠",
  "女王",
  "女",
];

const MALE_MARKERS = [
  "少年",
  "男性",
  "男子",
  "男孩",
  "公子",
  "少爷",
  "男声",
  "哥哥",
  "弟弟",
  "父亲",
  "爸爸",
  "大叔",
  "老头",
  "老翁",
  "老者",
  "老丈",
  "男",
];

const AGE_RE = /([一二三四五六七八九十百零两\d]+(?:岁|旬))?(?:的)?(少年|少女|孩童|儿童|青年|中年|老年|老人|老者|成年)/;

const PITCH_WORDS = ["高亢", "低沉", "浑厚", "尖细", "明亮"];
const TEXTURE_WORDS = ["沙哑", "浑厚", "清亮", "通透", "磁性", "气声", "干涩", "圆润", "干净", "清脆"];
const EMOTION_WORDS = [
  "冷峻",
  "冷漠",
  "偏冷",
  "温柔",
  "温和",
  "愤怒",
  "悲伤",
  "欢快",
  "严肃",
  "慵懒",
  "激动",
  "平静",
  "克制",
  "自信",
  "从容",
];
const PERSONALITY_WORDS = ["内敛", "外向", "活泼", "沉稳", "冷傲", "强势", "害羞", "冷静", "热情", "温和"];

// 外貌/设定里同样能推出声音的词：身形与眉眼提示音高/质感，气势提示情绪与性格。
const LOW_VOICE_CUES = ["低沉", "浑厚", "厚重", "粗重", "宽厚", "沙哑", "粗粝", "高大", "肩膀宽厚", "脊背笔直"];
const HIGH_VOICE_CUES = ["清亮", "清脆", "高亢", "尖细", "明亮", "清瘦", "少年", "少女"];
const AUTHORITY_CUES = ["威压", "威严", "压迫", "强势", "冷峻", "严肃", "不容置疑", "居高临下", "浓眉", "眼窝深"];
const GENTLE_CUES = ["和善", "温吞", "关切", "温和", "慈祥", "惋惜", "柔和"];
const RESTRAINED_CUES = ["隐忍", "克制", "倔强", "淡漠", "冷静", "沉默", "偏冷", "冷"];
const SLOW_CUES = ["缓慢", "偏慢", "沉稳", "老者", "六旬", "五旬", "七旬", "八旬", "年约六旬", "老年"];

function hasAny(text: string, words: readonly string[]): boolean {
  return words.some((word) => text.includes(word));
}

function firstMatch(text: string, words: readonly string[]): string | null {
  for (const word of words) {
    if (text.includes(word)) return word;
  }
  return null;
}

/** 性别从角色名、声音风格与描述里找；声音风格里的线索优先。找不到给「中性」。 */
function inferVoiceGender(...texts: string[]): "男性" | "女性" | "中性" {
  for (const text of texts) {
    if (!text) continue;
    if (FEMALE_MARKERS.some((marker) => text.includes(marker))) return "女性";
    if (MALE_MARKERS.some((marker) => text.includes(marker))) return "男性";
  }
  return "中性";
}

function inferAge(voiceStyle: string, description: string): string | null {
  for (const text of [voiceStyle, description]) {
    const hit = AGE_RE.exec(text);
    if (hit) return `${hit[1] ?? ""}${hit[2]}`;
  }
  return null;
}

function inferPitch(style: string, profile: string): string {
  const direct = firstMatch(style, PITCH_WORDS);
  if (direct) return direct;
  const combined = `${style} ${profile}`;
  if (hasAny(combined, LOW_VOICE_CUES)) return "低沉";
  if (hasAny(combined, HIGH_VOICE_CUES)) return "偏高";
  return "中等";
}

function inferTexture(style: string, profile: string): string {
  const direct = firstMatch(style, TEXTURE_WORDS);
  if (direct) return direct;
  const combined = `${style} ${profile}`;
  if (hasAny(combined, ["浑厚", "厚重", "粗重", "宽厚", "高大", "脊背笔直"])) return "浑厚";
  if (hasAny(combined, ["清亮", "清瘦", "少年", "少女"])) return "清亮";
  if (hasAny(combined, ["沙哑", "老者", "六旬", "七旬", "八旬"])) return "沙哑";
  return "干净";
}

function inferSpeed(style: string, profile: string): string {
  const direct = inferSpeedFromStyle(style);
  if (direct !== "适中") return direct;
  const combined = `${style} ${profile}`;
  if (hasAny(combined, SLOW_CUES) || hasAny(combined, AUTHORITY_CUES)) return "偏慢";
  if (hasAny(combined, ["少年", "少女", "急促", "轻快"])) return "偏快";
  return "适中";
}

function inferSpeedFromStyle(style: string): string {
  if (/语速[偏较]?快|快语速/.test(style)) return "偏快";
  if (/语速[偏较]?(?:慢|缓)|慢语速|缓语速/.test(style)) return "偏慢";
  return "适中";
}

function inferEmotion(style: string, profile: string): string {
  const direct = firstMatch(style, EMOTION_WORDS);
  if (direct) return direct;
  const combined = `${style} ${profile}`;
  if (hasAny(combined, AUTHORITY_CUES)) return "威严";
  if (hasAny(combined, GENTLE_CUES)) return "温和";
  if (hasAny(combined, RESTRAINED_CUES)) return "克制";
  return "自然";
}

function inferTone(style: string, profile: string): string {
  if (/语调/.test(style)) {
    if (hasAny(style, ["平稳", "平缓", "平直"])) return "平稳";
    if (hasAny(style, ["起伏", "抑扬", "上扬"])) return "有起伏";
  }
  const combined = `${style} ${profile}`;
  if (hasAny(combined, AUTHORITY_CUES) || hasAny(combined, SLOW_CUES)) return "平稳";
  return "自然";
}

function inferPersonality(style: string, profile: string): string {
  const direct = firstMatch(style, PERSONALITY_WORDS);
  if (direct) return direct;
  const combined = `${style} ${profile}`;
  if (hasAny(combined, AUTHORITY_CUES)) return "沉稳";
  if (hasAny(combined, GENTLE_CUES)) return "温和";
  if (hasAny(combined, RESTRAINED_CUES)) return "内敛";
  return "自然";
}

function inferVolume(style: string, profile: string): string {
  if (/音量[偏较]?[低轻小]/.test(style)) return "偏轻";
  if (/音量[偏较]?[高洪大足]/.test(style)) return "偏足";
  const combined = `${style} ${profile}`;
  if (hasAny(combined, AUTHORITY_CUES)) return "偏足";
  return "适中";
}

/**
 * 生成一段覆盖十二个维度的音色描述。
 *
 * `voiceStyle` 提供角色的音色、情绪等个性信息；它为空时从 `profileDescription` 的年龄、
 * 身形、眉眼气势继续推断音高、质感、语速、情绪与性格，避免只写「男性，中年」再堆一串
 * 中性默认值。推断不出的维度才落中性默认值，保留用户在弹窗里继续微调的空间。
 */
export function buildVoiceInstruct(voiceStyle: string, profileDescription: string, name = ""): string {
  const style = voiceStyle.trim();
  const profile = profileDescription.trim();
  const gender = inferVoiceGender(style, profile, name);
  const age = inferAge(style, profile) ?? "成年";
  const pitch = inferPitch(style, profile);
  const speed = inferSpeed(style, profile);
  const texture = inferTexture(style, profile);
  const emotion = inferEmotion(style, profile);
  const tone = inferTone(style, profile);
  const personality = inferPersonality(style, profile);
  const volume = inferVolume(style, profile);
  return [
    gender,
    age,
    `音高${pitch}`,
    `语速${speed}`,
    `音量${volume}`,
    "吐字清晰",
    "表达流畅",
    "口音标准普通话",
    `音色${texture}`,
    `情绪${emotion}`,
    `语调${tone}`,
    `性格${personality}`,
  ].join("，") + "。";
}
