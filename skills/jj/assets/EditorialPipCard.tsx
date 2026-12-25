import React from "react";
import {
  AbsoluteFill,
  Img,
  Video,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

type PipProps = {
  mediaType: "image" | "video";
  mediaAssetId: string;
  badge: string;
  caption: string;
  cardWidth: number;
  mediaHeight: number;
  bottomOffset: number;
  sourceInSec: number;
  sansFont: string;
};

export default function EditorialPipCard({
  item,
}: {
  item: { props: Partial<PipProps> };
}) {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const time = frame / fps;
  const durationSeconds = durationInFrames / fps;

  const p = item?.props ?? {};
  const mediaType = p.mediaType === "video" ? "video" : "image";
  const mediaAssetId = p.mediaAssetId ?? "";
  const badge = p.badge ?? "EVIDENCE";
  const caption = p.caption ?? "实证展示";
  const cardWidth = Number(p.cardWidth ?? 760);
  const mediaHeight = Number(p.mediaHeight ?? 275);
  const bottomOffset = Number(p.bottomOffset ?? 182);
  const sourceInSec = Number(p.sourceInSec ?? 0);
  const sansFont = p.sansFont ?? "Noto Sans SC";

  // 1. 物理弹簧入场（带微过冲回弹）
  const enterSpring = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 180, mass: 0.85 },
  });
  const enterOpacity = interpolate(time, [0, 0.14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // 2. 退场加速收束（最后 0.22s，ease-in 下沉 + 微缩 + 渐隐）
  const exitRaw = interpolate(durationSeconds - time, [0, 0.22], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitEase = exitRaw * exitRaw;

  const translateY =
    interpolate(enterSpring, [0, 1], [52, 0]) + exitEase * 28;
  const scale =
    interpolate(enterSpring, [0, 1], [0.88, 1]) * (1 - exitEase * 0.07);
  const rotate = interpolate(enterSpring, [0, 1], [-1.2, 0]);
  const cardOpacity = enterOpacity * (1 - exitEase);

  // 3. 停留期内部媒体 Ken Burns 微推进（打破死图感）
  const kbEnd = Math.max(1.2, durationSeconds - 0.25);
  const innerScale = interpolate(time, [0.28, kbEnd], [1, 1.035], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // 4. 下半屏柔和景深暗幕（压暗胸口衬衣背景，绝不遮挡人脸）
  const dimOpacity = enterOpacity * (1 - exitEase);

  const trimBefore = Math.max(0, Math.round(sourceInSec * fps));
  const trimAfter = trimBefore + durationInFrames + Math.round(fps);

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {/* 下半屏柔和景深暗幕 */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 600,
          opacity: dimOpacity,
          background:
            "linear-gradient(to top, rgba(16,16,16,0.44) 0%, rgba(16,16,16,0.20) 44%, rgba(16,16,16,0) 100%)",
        }}
      />

      {/* 新闻编辑风实体画中画容器 */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: bottomOffset,
          display: "flex",
          justifyContent: "center",
          alignItems: "flex-end",
        }}
      >
        <div
          style={{
            width: cardWidth,
            background: "#F3F3F1",
            border: "3px solid #1A1A1A",
            borderRadius: 14,
            overflow: "hidden",
            boxShadow:
              "7px 7px 0px #1A1A1A, 0px 18px 36px rgba(0, 0, 0, 0.30)",
            opacity: cardOpacity,
            transform: `translateY(${translateY}px) scale(${scale}) rotate(${rotate}deg)`,
            transformOrigin: "center bottom",
            fontFamily: `"${sansFont}", sans-serif`,
          }}
        >
          {/* 黑底顶栏 + 荧光黄角标 */}
          <div
            style={{
              height: 36,
              background: "#1A1A1A",
              padding: "0 14px",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
            }}
          >
            <span
              style={{
                background: "#FFEA00",
                color: "#1A1A1A",
                fontSize: 16,
                fontWeight: 700,
                padding: "2px 10px",
                borderRadius: 3,
                letterSpacing: "0.05em",
              }}
            >
              {badge}
            </span>
            <span
              style={{
                color: "#F3F3F1",
                fontSize: 16,
                fontWeight: 600,
                opacity: 0.92,
                letterSpacing: "0.03em",
              }}
            >
              {caption}
            </span>
          </div>

          {/* 媒体承载区（带缓慢 Ken Burns 微推进） */}
          <div
            style={{
              width: "100%",
              height: mediaHeight,
              background: mediaType === "video" ? "#0E1014" : "#FFFFFF",
              overflow: "hidden",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            {mediaAssetId ? (
              mediaType === "video" ? (
                <Video
                  src={mediaAssetId}
                  trimBefore={trimBefore}
                  trimAfter={trimAfter}
                  muted
                  style={{
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    transform: `scale(${innerScale})`,
                    transformOrigin: "center center",
                  }}
                />
              ) : (
                <Img
                  src={mediaAssetId}
                  style={{
                    width: "100%",
                    height: "100%",
                    objectFit: "contain",
                    transform: `scale(${innerScale})`,
                    transformOrigin: "center center",
                  }}
                />
              )
            ) : null}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
}
