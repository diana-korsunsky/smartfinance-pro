import type { ReactNode } from "react";

type MessageContentProps = {
  content: string;
  fallback?: string;
};

type ContentBlock =
  | {
      type: "paragraph";
      text: string;
    }
  | {
      type: "ordered-list" | "unordered-list";
      items: string[];
    };

export function MessageContent({ content, fallback = "" }: MessageContentProps) {
  const preparedContent = content.trim();

  if (!preparedContent) {
    return <div className="message-content">{fallback ? <p>{fallback}</p> : null}</div>;
  }

  return (
    <div className="message-content">
      {parseMarkdownBlocks(preparedContent).map((block, index) => {
        if (block.type === "paragraph") {
          return <p key={`${block.type}-${index}`}>{renderInlineMarkdown(block.text)}</p>;
        }

        const ListTag = block.type === "ordered-list" ? "ol" : "ul";
        return (
          <ListTag key={`${block.type}-${index}`}>
            {block.items.map((item, itemIndex) => (
              <li key={`${item}-${itemIndex}`}>{renderInlineMarkdown(item)}</li>
            ))}
          </ListTag>
        );
      })}
    </div>
  );
}

function parseMarkdownBlocks(content: string): ContentBlock[] {
  const blocks: ContentBlock[] = [];
  const paragraphLines: string[] = [];
  let listType: "ordered-list" | "unordered-list" | null = null;
  let listItems: string[] = [];

  function flushParagraph() {
    if (paragraphLines.length > 0) {
      blocks.push({ type: "paragraph", text: paragraphLines.join(" ") });
      paragraphLines.length = 0;
    }
  }

  function flushList() {
    if (listType && listItems.length > 0) {
      blocks.push({ type: listType, items: listItems });
      listType = null;
      listItems = [];
    }
  }

  content.split(/\r?\n/).forEach((rawLine) => {
    const line = rawLine.trim();
    if (!line) {
      flushParagraph();
      flushList();
      return;
    }

    const unorderedMatch = line.match(/^[-*]\s+(.+)$/);
    const orderedMatch = line.match(/^\d+\.\s+(.+)$/);
    if (unorderedMatch || orderedMatch) {
      flushParagraph();
      const nextType = unorderedMatch ? "unordered-list" : "ordered-list";
      if (listType && listType !== nextType) {
        flushList();
      }
      listType = nextType;
      listItems.push((unorderedMatch?.[1] ?? orderedMatch?.[1] ?? "").trim());
      return;
    }

    flushList();
    paragraphLines.push(line);
  });

  flushParagraph();
  flushList();
  return blocks;
}

function renderInlineMarkdown(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  const markdownPattern = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let lastIndex = 0;

  Array.from(text.matchAll(markdownPattern)).forEach((match, index) => {
    const token = match[0];
    const matchIndex = match.index ?? 0;

    if (matchIndex > lastIndex) {
      nodes.push(text.slice(lastIndex, matchIndex));
    }

    if (token.startsWith("**")) {
      nodes.push(<strong key={`strong-${index}`}>{token.slice(2, -2)}</strong>);
    } else {
      nodes.push(<code key={`code-${index}`}>{token.slice(1, -1)}</code>);
    }

    lastIndex = matchIndex + token.length;
  });

  if (lastIndex < text.length) {
    nodes.push(text.slice(lastIndex));
  }

  return nodes;
}
