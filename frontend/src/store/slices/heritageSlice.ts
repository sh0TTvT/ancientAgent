/**
 * 基于大模型的历史遗迹信息交互平台 - 历史遗迹状态管理
 * 管理遗迹搜索、详情、列表等状态
 */

import { createSlice, createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import { heritageService } from '../../services/heritageService';
import { 
  type HeritageSite, 
  type HeritageSiteSearchParams,
  type HeritageSiteSearchResponse 
} from '../../types';

// 遗迹状态接口
interface HeritageState {
  sites: HeritageSite[];
  currentSite: HeritageSite | null;
  searchResults: HeritageSiteSearchResponse | null;
  recommendedSites: HeritageSite[];
  loading: boolean;
  error: string | null;
  searchLoading: boolean;
}

// 初始状态
const initialState: HeritageState = {
  sites: [],
  currentSite: null,
  searchResults: null,
  recommendedSites: [],
  loading: false,
  error: null,
  searchLoading: false,
};

// 异步动作：搜索遗迹
export const searchSitesAsync = createAsyncThunk(
  'heritage/searchSites',
  async (params: HeritageSiteSearchParams, { rejectWithValue }) => {
    try {
      const response = await heritageService.searchSites(params);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to search sites');
    }
  }
);

// 异步动作：获取遗迹详情
export const getSiteAsync = createAsyncThunk(
  'heritage/getSite',
  async (siteId: number, { rejectWithValue }) => {
    try {
      const site = await heritageService.getSite(siteId);
      return site;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to get site');
    }
  }
);

// 异步动作：获取推荐遗迹
export const getRecommendedSitesAsync = createAsyncThunk(
  'heritage/getRecommendedSites',
  async (limit: number = 10, { rejectWithValue }) => {
    try {
      const sites = await heritageService.getRecommendedSites(limit);
      return sites;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to get recommended sites');
    }
  }
);

// 异步动作：获取所有遗迹
export const getAllSitesAsync = createAsyncThunk(
  'heritage/getAllSites',
  async (params: { page?: number; size?: number } = {}, { rejectWithValue }) => {
    try {
      // 提供默认值以满足PaginationParams接口
      const paginationParams = {
        page: params.page || 1,
        size: params.size || 20,
      };
      const response = await heritageService.getAllSites(paginationParams);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to get sites');
    }
  }
);

// 创建遗迹slice
const heritageSlice = createSlice({
  name: 'heritage',
  initialState,
  reducers: {
    // 设置当前遗迹
    setCurrentSite: (state, action: PayloadAction<HeritageSite | null>) => {
      state.currentSite = action.payload;
    },
    // 清除搜索结果
    clearSearchResults: (state) => {
      state.searchResults = null;
    },
    // 清除错误
    clearError: (state) => {
      state.error = null;
    },
    // 添加遗迹到列表
    addSite: (state, action: PayloadAction<HeritageSite>) => {
      state.sites.unshift(action.payload);
    },
    // 更新遗迹信息
    updateSite: (state, action: PayloadAction<HeritageSite>) => {
      const index = state.sites.findIndex(site => site.id === action.payload.id);
      if (index !== -1) {
        state.sites[index] = action.payload;
      }
      if (state.currentSite?.id === action.payload.id) {
        state.currentSite = action.payload;
      }
    },
    // 删除遗迹
    removeSite: (state, action: PayloadAction<number>) => {
      state.sites = state.sites.filter(site => site.id !== action.payload);
      if (state.currentSite?.id === action.payload) {
        state.currentSite = null;
      }
    },
  },
  extraReducers: (builder) => {
    // 搜索遗迹
    builder
      .addCase(searchSitesAsync.pending, (state) => {
        state.searchLoading = true;
        state.error = null;
      })
      .addCase(searchSitesAsync.fulfilled, (state, action: PayloadAction<HeritageSiteSearchResponse>) => {
        state.searchLoading = false;
        state.searchResults = action.payload;
        state.error = null;
      })
      .addCase(searchSitesAsync.rejected, (state, action) => {
        state.searchLoading = false;
        state.error = action.payload as string;
      });

    // 获取遗迹详情
    builder
      .addCase(getSiteAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(getSiteAsync.fulfilled, (state, action: PayloadAction<HeritageSite>) => {
        state.loading = false;
        state.currentSite = action.payload;
        state.error = null;
      })
      .addCase(getSiteAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // 获取推荐遗迹
    builder
      .addCase(getRecommendedSitesAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(getRecommendedSitesAsync.fulfilled, (state, action: PayloadAction<HeritageSite[]>) => {
        state.loading = false;
        state.recommendedSites = action.payload;
        state.error = null;
      })
      .addCase(getRecommendedSitesAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // 获取所有遗迹
    builder
      .addCase(getAllSitesAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(getAllSitesAsync.fulfilled, (state, action: PayloadAction<HeritageSiteSearchResponse>) => {
        state.loading = false;
        state.sites = action.payload.results;
        state.error = null;
      })
      .addCase(getAllSitesAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });
  },
});

// 导出action creators
export const {
  setCurrentSite,
  clearSearchResults,
  clearError,
  addSite,
  updateSite,
  removeSite,
} = heritageSlice.actions;

// 选择器
export const selectHeritage = (state: { heritage: HeritageState }) => state.heritage;
export const selectSites = (state: { heritage: HeritageState }) => state.heritage.sites;
export const selectCurrentSite = (state: { heritage: HeritageState }) => state.heritage.currentSite;
export const selectSearchResults = (state: { heritage: HeritageState }) => state.heritage.searchResults;
export const selectRecommendedSites = (state: { heritage: HeritageState }) => state.heritage.recommendedSites;
export const selectHeritageLoading = (state: { heritage: HeritageState }) => state.heritage.loading;
export const selectSearchLoading = (state: { heritage: HeritageState }) => state.heritage.searchLoading;
export const selectHeritageError = (state: { heritage: HeritageState }) => state.heritage.error;

export default heritageSlice.reducer; 