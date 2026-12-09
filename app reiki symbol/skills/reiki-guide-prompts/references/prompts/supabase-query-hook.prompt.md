---
name: "supabase-query-hook"
description: "Supabase query hook template — useSections / useSymbols"
applyTo:
  - "src/hooks/**"
---

Title: Supabase query hook template — `useSections` / `useSymbols`

Goal
- Згенерувати шаблон повторно використовуваного React hook для запитів до Supabase з патерном `{ data, loading, error, refresh }`.
- Хуки повинні бути простими, підтримувати опції (`enabled`, фільтри, пагінацію), захищати від оновлення стану після unmount і бути зручними для тестування.

Files to produce
- `src/hooks/useSections.js` — hook для `sections`
- `src/hooks/useSymbols.js` — hook для `symbols`

Optional
- `src/hooks/useSymbol.js` — хук для підвантаження одного символа (по id)

Requirements
- Імпортувати `supabase` з `@/lib/supabase` (шлях може відрізнятись в залежності від місця файлу; виправте відносний шлях, якщо потрібно).
- Хук має:
  - виконувати запит у `useEffect` або через `refresh()`;
  - повертати `loading` під час fetch, обробляти `error` і надавати `refresh()`;
  - захищати від оновлення стану після unmount (`useRef` або прапорець cancelled);
  - встановлювати `error` в `null` перед початком нового запиту.
- Для `useSections({ includeHidden = false })` — опціональний параметр; RLS має бути джерелом прав доступу (не дублюйте серверну логіку на клієнті).

Expected output
- Повні JS-файли/hooks з типовою реалізацією (useState, useEffect, useRef/useCallback там де потрібно).
- Короткі коментарі у коді (що робить кожна частина). Код має бути головним.
- Мінімальні приклади: `useSections` та `useSymbols` (повні робочі приклади, готові до вставки в `src/hooks/`).

Example (псевдо)
export default function useSections() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  async function fetch() {
    setLoading(true);
    const { data, error } = await supabase.from('sections').select('*');
    if (error) setError(error);
    else setData(data);
    setLoading(false);
  }

  useEffect(() => { fetch(); }, []);
  return { data, loading, error, refresh: fetch };
}

// --- Example: full useSections.js ---
/*
import { useState, useEffect, useRef, useCallback } from 'react';
import supabase from '@/lib/supabase'; // adjust path as needed

export default function useSections({ includeHidden = false, enabled = true } = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(Boolean(enabled));
  const [error, setError] = useState(null);
  const mountedRef = useRef(true);

  useEffect(() => { return () => { mountedRef.current = false; }; }, []);

  const fetchSections = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      let query = supabase.from('sections').select('*');
      if (!includeHidden) query = query.eq('is_hidden', false);
      const { data: res, error: fetchError } = await query;
      if (!mountedRef.current) return;
      if (fetchError) setError(fetchError);
      else setData(res);
    } catch (err) {
      if (!mountedRef.current) return;
      setError(err);
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, [includeHidden]);

  useEffect(() => {
    if (!enabled) return;
    fetchSections();
  }, [fetchSections, enabled]);

  return { data, loading, error, refresh: fetchSections };
}
*/

// --- Example: full useSymbols.js ---
/*
import { useState, useEffect, useRef, useCallback } from 'react';
import supabase from '@/lib/supabase'; // adjust path as needed

export default function useSymbols({ sectionId = null, page = 1, perPage = 20, enabled = true } = {}) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(Boolean(enabled));
  const [error, setError] = useState(null);
  const mountedRef = useRef(true);

  useEffect(() => { return () => { mountedRef.current = false; }; }, []);

  const fetchSymbols = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      let query = supabase.from('symbols').select('*');
      if (sectionId) query = query.eq('section_id', sectionId);
      const from = (page - 1) * perPage;
      const to = page * perPage - 1;
      query = query.range(from, to);
      const { data: res, error: fetchError } = await query;
      if (!mountedRef.current) return;
      if (fetchError) setError(fetchError);
      else setData(res);
    } catch (err) {
      if (!mountedRef.current) return;
      setError(err);
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }, [sectionId, page, perPage]);

  useEffect(() => { if (!enabled) return; fetchSymbols(); }, [fetchSymbols, enabled]);

  return { data, loading, error, refresh: fetchSymbols };
}
*/

Notes
- Рекомендується покладатись на RLS для фільтрації доступного контенту; не дублюйте серверну логіку на клієнті.
- Adjust import paths depending on where hooks are placed; examples assume `src/hooks/` рядом з `src/lib/`.