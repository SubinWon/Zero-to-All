"use client";

import { useEffect, useRef } from "react";
import { animate, stagger } from "animejs";

// 用法：<AnimatedCardGrid className="dashboard-grid">… hero + 几张卡片 …</AnimatedCardGrid>
// 同一份"卡片飞入"动画，写一次，到处用。
// 各个视图都把自己的 dashboard-grid 套在它里头，
// 里面所有 .card（hero 不是 card，不动）都自动获得 stagger 弹性入场。
//
// replayKey 是可选的"内容指纹"：卡片列表由后端数据动态更新时，
// 传一个随列表内容变化的字符串，effect 就会重播动画。
// 主页、文字实验室不传，值是 undefined，依赖不变，仍然只在挂载时跑一次。
export default function AnimatedCardGrid({ className, children, replayKey }) {
  const ref = useRef(null);

  useEffect(() => {
    const root = ref.current;
    if (!root) return;
    const cards = root.querySelectorAll(".card");
    animate(cards, {
      opacity: [0, 1],
      translateY: [24, 0],
      delay: stagger(120),     // 每张卡错开 120ms
      duration: 700,
      ease: "outBack",         // 弹性落地
    });
  }, [replayKey]);

  return (
    <section ref={ref} className={className}>
      {children}
    </section>
  );
}
