'use client';

import React, { useState } from 'react';
import { Megaphone, Pencil, Plus, Trash2, Upload } from 'lucide-react';
import AdminPage, { StatusPill } from '@/components/admin/AdminPage';
import ConfirmDialog from '@/components/admin/ConfirmDialog';
import Field from '@/components/ui/Field';
import Modal from '@/components/ui/Modal';
import { EmptyBlock, ErrorBlock, LoadingBlock, Notice } from '@/components/ui/States';
import { btnDanger, btnGhost, btnPrimary, cardCls, inputCls } from '@/components/ui/styles';
import { useAction } from '@/hooks/useAction';
import { useLoad } from '@/hooks/useLoad';
import { createTvAd, deleteTvAd, listAllTvAds, updateTvAd, uploadTvAdImage } from '@/lib/api';
import { formatDate, todayISO } from '@/lib/format';
import { photoUploadErrorMessage } from '@/lib/imageUpload';
import type { TvAd } from '@/lib/types';

interface FormState { advertiser: string; image_url: string; placement: TvAd['placement']; start_date: string; end_date: string; sort_order: string; is_active: boolean }
const blank: FormState = { advertiser: '', image_url: '', placement: 'banner', start_date: '', end_date: '', sort_order: '0', is_active: true };

function runState(ad: TvAd): string {
  const today = todayISO();
  if (!ad.is_active) return 'Switched off';
  if (ad.start_date && ad.start_date > today) return `Starts ${formatDate(ad.start_date)}`;
  if (ad.end_date && ad.end_date < today) return `Ended ${formatDate(ad.end_date)}`;
  return ad.end_date ? `Showing until ${formatDate(ad.end_date)}` : 'Showing';
}

export default function TvAdsAdmin() {
  const list = useLoad(listAllTvAds, []);
  const action = useAction();
  const [editing, setEditing] = useState<{ id: number | null; form: FormState } | null>(null);
  const [toDelete, setToDelete] = useState<TvAd | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const set = <K extends keyof FormState>(key: K, value: FormState[K]) =>
    setEditing((cur) => (cur ? { ...cur, form: { ...cur.form, [key]: value } } : cur));
  const close = () => { setEditing(null); setUploadError(null); action.clear(); };

  async function onFile(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    setUploadError(null);
    setUploading(true);
    try {
      set('image_url', await uploadTvAdImage(file));
    } catch (err) {
      setUploadError(photoUploadErrorMessage(err, 'Photo uploads are not set up yet. Paste an image link instead.'));
    } finally {
      setUploading(false);
    }
  }

  async function save(e: React.FormEvent) {
    e.preventDefault();
    if (!editing) return;
    const { id, form } = editing;
    const payload = {
      advertiser: form.advertiser.trim(), image_url: form.image_url.trim(), placement: form.placement,
      start_date: form.start_date || null, end_date: form.end_date || null,
      sort_order: Number(form.sort_order) || 0, is_active: form.is_active,
    };
    const ok = await action.run(() => (id === null ? createTvAd(payload) : updateTvAd(id, payload)), 'Advertisement saved. The TV picks it up within 5 minutes.');
    if (ok) { close(); list.reload(); }
  }

  async function remove() {
    if (!toDelete) return;
    const ok = await action.run(() => deleteTvAd(toDelete.id), 'Advertisement deleted.');
    if (ok) { setToDelete(null); list.reload(); }
  }

  return (
    <AdminPage
      title="TV Advertisements"
      description="Sponsor ads on the lobby TV (/tv): a bottom banner, or the full screen between scenes. Switch either on or off in Temple Info > Show on lobby TV."
      actions={<button type="button" className={btnPrimary} onClick={() => setEditing({ id: null, form: { ...blank } })}><Plus className="h-4 w-4" aria-hidden="true" /> Add advertisement</button>}
    >
      {action.success && <div className="mb-4"><Notice kind="success">{action.success}</Notice></div>}
      {action.error && !editing && <div className="mb-4"><Notice kind="error">{action.error}</Notice></div>}

      {list.loading ? <LoadingBlock /> : list.error ? <ErrorBlock message={list.error} onRetry={list.reload} /> : !list.data?.length ? (
        <EmptyBlock icon={<Megaphone className="h-10 w-10" />} title="No advertisements yet" hint="Until you add one, the TV shows an 'Advertise here' banner with the temple phone number." />
      ) : (
        <ul className="grid gap-3 md:grid-cols-2">
          {list.data.map((ad) => (
            <li key={ad.id} className={`${cardCls} overflow-hidden`}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={ad.image_url} alt={ad.advertiser} loading="lazy" className={`${ad.placement === 'fullscreen' ? 'aspect-video' : 'aspect-[11/1]'} w-full bg-gray-100 object-contain`} />
              <div className="flex items-center justify-between gap-2 p-3">
                <div className="min-w-0">
                  <p className="truncate font-medium text-gray-900">{ad.advertiser}</p>
                  <p className="text-xs text-gray-500">{ad.placement === 'fullscreen' ? 'Full screen' : 'Banner'} · {runState(ad)}</p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <StatusPill on={ad.is_active} />
                  <button type="button" className={btnGhost} aria-label={`Edit ${ad.advertiser}`}
                          onClick={() => setEditing({ id: ad.id, form: { advertiser: ad.advertiser, image_url: ad.image_url, placement: ad.placement, start_date: ad.start_date ?? '', end_date: ad.end_date ?? '', sort_order: String(ad.sort_order), is_active: ad.is_active } })}>
                    <Pencil className="h-4 w-4" />
                  </button>
                  <button type="button" className={btnDanger} aria-label={`Delete ${ad.advertiser}`} onClick={() => setToDelete(ad)}><Trash2 className="h-4 w-4" /></button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}

      {editing && (
        <Modal title={editing.id === null ? 'Add advertisement' : 'Edit advertisement'} onClose={close}>
          <form onSubmit={save} className="space-y-4">
            {action.error && <Notice kind="error">{action.error}</Notice>}
            <Field label="Advertiser name" required><input className={inputCls} maxLength={100} value={editing.form.advertiser} onChange={(e) => set('advertiser', e.target.value)} /></Field>
            <Field label="Where it shows">
              <select className={inputCls} value={editing.form.placement} onChange={(e) => set('placement', e.target.value as TvAd['placement'])}>
                <option value="banner">Bottom banner (always visible)</option>
                <option value="fullscreen">Full screen (12 seconds between scenes)</option>
              </select>
            </Field>
            <Field label="Ad image" hint={editing.form.placement === 'fullscreen' ? 'Full screen: 1920 x 1080 pixels. Upload it, or paste a web address.' : 'Wide banner, about 1800 x 160 pixels. Upload it, or paste a web address.'}>
              <div>
                <label className={`${btnGhost} cursor-pointer`}>
                  <Upload className="h-4 w-4" aria-hidden="true" /> {uploading ? 'Uploading…' : 'Upload image'}
                  <input type="file" accept="image/*" className="hidden" disabled={uploading} onChange={onFile} />
                </label>
                {uploadError && <p className="mt-1 text-xs text-red-600">{uploadError}</p>}
                <input className={`${inputCls} mt-2`} inputMode="url" required placeholder="https://…" value={editing.form.image_url} onChange={(e) => set('image_url', e.target.value)} />
              </div>
            </Field>
            {/^(https?:\/\/|\/)/.test(editing.form.image_url) && (
              // eslint-disable-next-line @next/next/no-img-element
              <img src={editing.form.image_url} alt="Preview" className={`${editing.form.placement === 'fullscreen' ? 'aspect-video' : 'aspect-[11/1]'} w-full rounded-lg border border-gray-200 object-contain`} />
            )}
            <div className="grid gap-4 sm:grid-cols-3">
              <Field label="Starts" hint="Optional"><input type="date" className={inputCls} value={editing.form.start_date} onChange={(e) => set('start_date', e.target.value)} /></Field>
              <Field label="Ends" hint="Optional"><input type="date" className={inputCls} min={editing.form.start_date || undefined} value={editing.form.end_date} onChange={(e) => set('end_date', e.target.value)} /></Field>
              <Field label="Order" hint="Smaller first"><input type="number" min={0} className={inputCls} value={editing.form.sort_order} onChange={(e) => set('sort_order', e.target.value)} /></Field>
            </div>
            <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={editing.form.is_active} onChange={(e) => set('is_active', e.target.checked)} /> Show this advertisement</label>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" className={btnGhost} onClick={close}>Cancel</button>
              <button type="submit" className={btnPrimary} disabled={action.busy || uploading || editing.form.advertiser.trim().length < 2 || !editing.form.image_url.trim()}>{action.busy ? 'Saving…' : 'Save'}</button>
            </div>
          </form>
        </Modal>
      )}

      {toDelete && (
        <ConfirmDialog title="Delete advertisement?" message={`This permanently deletes the advertisement for ${toDelete.advertiser}.`} confirmLabel="Delete" danger busy={action.busy} onConfirm={remove} onCancel={() => setToDelete(null)} />
      )}
    </AdminPage>
  );
}
