import { ref, reactive } from 'vue'

export function useListPage({ fetchApi, defaultFilters = {}, defaultPageSize = 20, mapParams, mapResponse }) {
  const list = ref([])
  const total = ref(0)
  const loading = ref(false)
  const error = ref(null)

  const filters = reactive({ ...defaultFilters })
  const pagination = reactive({ page: 1, pageSize: defaultPageSize })

  async function fetchList() {
    loading.value = true
    error.value = null
    try {
      const params = mapParams
        ? mapParams({ filters, pagination })
        : { page: pagination.page, page_size: pagination.pageSize, ...filters }

      const res = await fetchApi(params)
      const mapped = mapResponse ? mapResponse(res) : res

      list.value = mapped.items ?? []
      total.value = mapped.total ?? 0
    } catch (e) {
      error.value = e?.message || '加载失败'
      list.value = []
      total.value = 0
    } finally {
      loading.value = false
    }
  }

  function resetFilters() {
    Object.keys(filters).forEach(k => { filters[k] = defaultFilters[k] ?? '' })
    pagination.page = 1
    fetchList()
  }

  function onPageChange() {
    fetchList()
  }

  function onSearch() {
    pagination.page = 1
    fetchList()
  }

  return {
    list, total, loading, error,
    filters, pagination,
    fetchList, resetFilters, onPageChange, onSearch,
  }
}
