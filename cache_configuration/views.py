# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.core.cache import cache
from django.shortcuts import render
from hff_mis.settings import CACHES as cache_settings
# Create your views here.

def generate_cache_key(cache_key):
   return cache_settings.get("default")['INSTANCE_PREFIX'] + "__" + cache_key  
    

# common function for Setting Cache
def cache_set_with_namespace(namespace, key, value,cache_time = None):
     namespace_key = "__NS__"+cache_settings.get("default")['INSTANCE_PREFIX'] + "__" +namespace+"__NS__"
     ns_list = cache.get(namespace_key)
     if not ns_list:
          ns_list = []
     if key not in  ns_list:
        ns_list.append(key)
     if cache_time:
        cache.set(namespace_key, ns_list,cache_time)
     else:
        cache.set(namespace_key, ns_list,86400)
     cache.set(key,value)

#common function for Deleting Cahce
def cache_delete_namespace(namespace):
    namespace_key = "__NS__"+cache_settings.get("default")['INSTANCE_PREFIX'] + "__" +namespace+"__NS__"
   #  namespace_key = "__NS__"+namespace+"__NS__"
    cache_list = cache.get(namespace_key)
    if cache_list:
        for i in cache_list:
            cache.delete(str(i))
    cache.set(namespace_key, [])

# usage: 
# cache_delete_namespace("LandingPageRollup")