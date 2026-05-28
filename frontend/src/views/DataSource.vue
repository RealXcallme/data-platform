<template>
  <div class="page-container">
    <div class="page-header">
      <h1>数据源接入</h1>
      <p>管理所有数据源连接，支持数据库、API、文件与 Kafka 消息队列</p>
    </div>
    <DataSourceList />
  </div>
</template>

<script setup>
import DataSourceList from './datasource/DataSourceList.vue'
</script>
