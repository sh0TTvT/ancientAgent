/**
 * 基于大模型的历史遗迹信息交互平台 - 参考资料显示组件
 * 显示AI回答的参考资料和来源信息
 */

import React from 'react';
import { Collapse, Card, Typography, Tag, Empty } from 'antd';
import { LinkOutlined, FileTextOutlined } from '@ant-design/icons';

const { Text, Paragraph } = Typography;
const { Panel } = Collapse;

interface ReferenceChunk {
  content: string;
  document_name?: string;
  document_id?: string;
  similarity?: number;
  id?: string;
}

interface Reference {
  chunks: ReferenceChunk[];
  total: number;
  doc_aggs?: Array<{
    doc_name: string;
    doc_id: string;
    count: number;
  }>;
}

interface ReferenceDisplayProps {
  references: Reference;
  className?: string;
}

const ReferenceDisplay: React.FC<ReferenceDisplayProps> = ({ references, className = '' }) => {
  if (!references || !references.chunks || references.chunks.length === 0) {
    return (
      <Card size="small" className={`mt-2 ${className}`}>
        <Empty 
          image={Empty.PRESENTED_IMAGE_SIMPLE} 
          description="暂无参考资料"
          className="py-2"
        />
      </Card>
    );
  }

  const { chunks, total, doc_aggs } = references;

  return (
    <Collapse size="small" className={`mt-2 ${className}`}>
      <Panel 
        header={
          <div className="flex items-center">
            <LinkOutlined className="mr-2" />
            <Text>参考资料 ({total})</Text>
            {doc_aggs && doc_aggs.length > 0 && (
              <Text className="ml-2 text-gray-500">
                来自 {doc_aggs.length} 个文档
              </Text>
            )}
          </div>
        }
        key="references"
      >
        <div className="space-y-3">
          {/* 文档汇总 */}
          {doc_aggs && doc_aggs.length > 0 && (
            <div className="mb-3">
              <Text className="text-sm font-medium text-gray-600 block mb-2">
                文档来源:
              </Text>
              <div className="flex flex-wrap gap-1">
                {doc_aggs.map((doc, index) => (
                  <Tag key={index} icon={<FileTextOutlined />} color="blue">
                    {doc.doc_name} ({doc.count})
                  </Tag>
                ))}
              </div>
            </div>
          )}

          {/* 参考片段 */}
          <div className="space-y-2">
            <Text className="text-sm font-medium text-gray-600 block">
              相关内容:
            </Text>
            {chunks.map((chunk, index) => (
              <Card key={chunk.id || index} size="small" className="bg-gray-50 border-l-4 border-l-blue-400">
                <div className="space-y-2">
                  {chunk.document_name && (
                    <div className="flex items-center justify-between">
                      <Text className="text-xs text-gray-500">
                        📄 {chunk.document_name}
                      </Text>
                      {chunk.similarity !== undefined && (
                        <Tag color="green" className="text-xs">
                          相似度: {(chunk.similarity * 100).toFixed(1)}%
                        </Tag>
                      )}
                    </div>
                  )}
                  <Paragraph 
                    className="text-sm mb-0"
                    ellipsis={{ rows: 3, expandable: true, symbol: '展开' }}
                  >
                    {chunk.content}
                  </Paragraph>
                </div>
              </Card>
            ))}
          </div>
        </div>
      </Panel>
    </Collapse>
  );
};

export default ReferenceDisplay; 