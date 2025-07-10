/**
 * 基于大模型的历史遗迹信息交互平台 - 历史遗迹服务
 * 处理遗迹搜索、查看、管理等遗迹相关API
 */

import { api } from './api';
import { 
  type HeritageSite, 
  type HeritageSiteCreate, 
  type HeritageSiteUpdate,
  type HeritageSiteSearchParams,
  type HeritageSiteSearchResponse,
  type PaginationParams 
} from '../types';

export const heritageService = {
  /**
   * 搜索历史遗迹
   * @param params 搜索参数
   * @returns 搜索结果
   */
  async searchSites(params: HeritageSiteSearchParams): Promise<HeritageSiteSearchResponse> {
    return api.get<HeritageSiteSearchResponse>('/v1/heritage/search', params);
  },

  /**
   * 获取遗迹详细信息
   * @param siteId 遗迹ID
   * @returns 遗迹详细信息
   */
  async getSite(siteId: number): Promise<HeritageSite> {
    return api.get<HeritageSite>(`/v1/heritage/sites/${siteId}`);
  },

  /**
   * 获取所有遗迹列表（分页）
   * @param params 分页参数
   * @returns 遗迹列表
   */
  async getAllSites(params?: PaginationParams): Promise<HeritageSiteSearchResponse> {
    return api.get<HeritageSiteSearchResponse>('/v1/heritage/sites', params);
  },

  /**
   * 获取推荐遗迹列表
   * @param limit 推荐数量限制
   * @returns 推荐遗迹列表
   */
  async getRecommendedSites(limit: number = 10): Promise<HeritageSite[]> {
    return api.get<HeritageSite[]>('/v1/heritage/recommended', { limit });
  },

  /**
   * 按朝代获取遗迹统计
   * @returns 朝代统计信息
   */
  async getDynastyStats(): Promise<Array<{ dynasty: string; count: number }>> {
    return api.get<Array<{ dynasty: string; count: number }>>('/v1/heritage/dynasty-stats');
  },

  /**
   * 按地区获取遗迹统计
   * @returns 地区统计信息
   */
  async getLocationStats(): Promise<Array<{ location: string; count: number }>> {
    return api.get<Array<{ location: string; count: number }>>('/v1/heritage/location-stats');
  },

  /**
   * 获取热门搜索关键词
   * @param limit 关键词数量限制
   * @returns 热门关键词列表
   */
  async getPopularKeywords(limit: number = 20): Promise<string[]> {
    return api.get<string[]>('/v1/heritage/popular-keywords', { limit });
  },

  /**
   * 获取相似遗迹推荐
   * @param siteId 基准遗迹ID
   * @param limit 推荐数量限制
   * @returns 相似遗迹列表
   */
  async getSimilarSites(siteId: number, limit: number = 5): Promise<HeritageSite[]> {
    return api.get<HeritageSite[]>(`/v1/heritage/sites/${siteId}/similar`, { limit });
  },

  // 以下为管理员功能

  /**
   * 创建新的历史遗迹（管理员）
   * @param siteData 遗迹数据
   * @returns 创建的遗迹信息
   */
  async createSite(siteData: HeritageSiteCreate): Promise<HeritageSite> {
    return api.post<HeritageSite>('/v1/admin/heritage/sites', siteData);
  },

  /**
   * 更新遗迹信息（管理员）
   * @param siteId 遗迹ID
   * @param updates 更新数据
   * @returns 更新后的遗迹信息
   */
  async updateSite(siteId: number, updates: HeritageSiteUpdate): Promise<HeritageSite> {
    return api.put<HeritageSite>(`/v1/admin/heritage/sites/${siteId}`, updates);
  },

  /**
   * 删除遗迹（管理员）
   * @param siteId 遗迹ID
   * @returns 删除结果
   */
  async deleteSite(siteId: number): Promise<{ message: string }> {
    return api.delete<{ message: string }>(`/v1/admin/heritage/sites/${siteId}`);
  },

  /**
   * 批量删除遗迹（管理员）
   * @param siteIds 遗迹ID列表
   * @returns 删除结果
   */
  async deleteSites(siteIds: number[]): Promise<{ message: string }> {
    return api.post<{ message: string }>('/v1/admin/heritage/sites/batch-delete', { 
      site_ids: siteIds 
    });
  },

  /**
   * 批量导入遗迹数据（管理员）
   * @param sites 遗迹数据列表
   * @returns 导入结果
   */
  async importSites(sites: HeritageSiteCreate[]): Promise<{ message: string; imported: number }> {
    return api.post<{ message: string; imported: number }>('/v1/admin/heritage/import', { sites });
  },

  /**
   * 导出遗迹数据（管理员）
   * @param format 导出格式
   * @returns 导出文件内容或下载链接
   */
  async exportSites(format: 'json' | 'csv' | 'excel' = 'json'): Promise<{ download_url: string }> {
    return api.get<{ download_url: string }>('/v1/admin/heritage/export', { format });
  },

  /**
   * 重建搜索索引（管理员）
   * @returns 重建结果
   */
  async rebuildSearchIndex(): Promise<{ message: string }> {
    return api.post<{ message: string }>('/v1/admin/heritage/rebuild-index');
  },

  /**
   * 上传遗迹图片
   * @param siteId 遗迹ID
   * @param file 图片文件
   * @returns 上传结果
   */
  async uploadImage(siteId: number, file: File): Promise<{ url: string }> {
    const formData = new FormData();
    formData.append('file', file);
    
    // 使用fetch处理文件上传
    const token = localStorage.getItem('access_token');
    const response = await fetch(`/api/v1/admin/heritage/sites/${siteId}/images`, {
      method: 'POST',
      headers: {
        'Authorization': token ? `Bearer ${token}` : '',
      },
      body: formData,
    });
    
    if (!response.ok) {
      throw new Error('Image upload failed');
    }
    
    return response.json();
  },

  /**
   * 删除遗迹图片
   * @param siteId 遗迹ID
   * @param imageUrl 图片URL
   * @returns 删除结果
   */
  async deleteImage(siteId: number, imageUrl: string): Promise<{ message: string }> {
    return api.post<{ message: string }>(`/v1/admin/heritage/sites/${siteId}/images/delete`, {
      image_url: imageUrl
    });
  },
}; 