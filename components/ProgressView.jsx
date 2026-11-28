"use client";

// 开发进度页。和主页一样：先用 site.js 的 progress 打底，
// 再用 useEffect 去 GET /api/progress，拿到后端数据后 setData 更新界面。
// 请求失败（后端没跑、跨源被拦）就保留打底数据，错误打到控制台，页面不崩。
// 能这样"先打底再覆盖"，是因为后端返回的结构和 site.js 里的 progress 完全一致。
import { useEffect, useState } from "react";
import Nav from "./Nav.jsx";
import PageHeading from "./PageHeading.jsx";
import AnimatedCardGrid from "./AnimatedCardGrid.jsx";
import { progress } from "../data/site.js";
const API = process.env.NEXT_PUBLIC_API_BASE_URL;

// 时间线每条记录是一个 <li>，并且带 .card：
// AnimatedCardGrid 只给 .card 做入场动画，逐条错开 120ms。
// 外层容器故意不加 .card/.panel——避免"卡里套卡"和动画叠加。
export default function ProgressView() {
  const [data, setData] = useState(progress);

  useEffect(() => {
    async function loadProgress() {
      try {
        const res = await fetch(`${API}/api/progress`);
        if (!res.ok) {
          throw new Error(`进度数据加载失败：${res.status}`);
        }
        setData(await res.json());
      } catch (error) {
        console.error(error);
      }
    }

    loadProgress();
  }, []);

  // 用"日期-标题"拼一个内容指纹。AnimatedCardGrid 拿它当 effect 依赖：
  // 指纹不变就不重播；后端真的多/少/改了条目，指纹变化，动画重跑，
  // 新插入的 .card 才不会一直停在 opacity:0（那是 CSS 的初始状态）。
  const replayKey = data.entries
    .map((entry) => `${entry.date}-${entry.title}`)
    .join("|");

  return (
    <AnimatedCardGrid className="dashboard-grid" replayKey={replayKey}>
      <article className="hero-stage panel-full">
        <Nav />
        <PageHeading title={data.heroTitle} subtitle={data.heroSubtitle} />
      </article>

      <section className="panel-full progress-panel">
        <ol className="progress-timeline" aria-label="开发记录">
          {data.entries.map((entry) => (
            <li className="progress-item card" key={`${entry.date}-${entry.title}`}>
              <time className="progress-date" dateTime={entry.date}>
                {entry.date}
              </time>
              <span className="progress-dot" aria-hidden="true" />
              <article className="progress-entry">
                <h3 className="progress-entry-title">{entry.title}</h3>
                <ul className="progress-changes">
                  {entry.changes.map((change) => (
                    <li key={change}>{change}</li>
                  ))}
                </ul>
              </article>
            </li>
          ))}
        </ol>
      </section>
    </AnimatedCardGrid>
  );
}
