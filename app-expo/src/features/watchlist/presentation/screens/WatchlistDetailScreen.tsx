import { Check, Pencil } from 'lucide-react-native';
import { useEffect, useState } from 'react';
import { FlatList, Text, View } from 'react-native';
import type { Asset, WatchlistItemView, WatchlistSort } from '../../business/models';
import { useAddWatchlistItem } from '../../business/useCases/addWatchlistItemUseCase';
import { useWatchlist } from '../../business/useCases/getWatchlistUseCase';
import { useWatchlistItems } from '../../business/useCases/listWatchlistItemsUseCase';
import { useRemoveWatchlistItem } from '../../business/useCases/removeWatchlistItemUseCase';
import { useReorderWatchlistItems } from '../../business/useCases/reorderWatchlistItemsUseCase';
import { sortWatchlistItems } from '../../business/useCases/sortWatchlistItemsUseCase';
import { Button } from '../components/Button';
import { Column } from '../components/Column';
import { EmptyState } from '../components/EmptyState';
import { ErrorBanner } from '../components/ErrorBanner';
import { ErrorState } from '../components/ErrorState';
import { Header } from '../components/Header';
import { LoadingState } from '../components/LoadingState';
import { LoadMoreFooter } from '../components/LoadMoreFooter';
import { PartialDataBanner } from '../components/PartialDataBanner';
import { Screen } from '../components/Screen';
import { SearchInput } from '../components/SearchInput';
import { SearchResults } from '../components/SearchResults';
import { SortToggle } from '../components/SortToggle';
import { WatchlistItemCard } from '../components/WatchlistItemCard';
import { countLabel, errorMessage } from '../format';

export function WatchlistDetailScreen({ id }: { id: number }) {
  const [sort, setSort] = useState<WatchlistSort>('saved');
  const [sortOnServer, setSortOnServer] = useState(false);
  const saved = useWatchlist(id);
  const ranked = useWatchlist(id, 'daily_change', sortOnServer);
  const watchlist = saved.data;
  const { error, isPending, refetch } = saved;
  // The query behind the list on screen.
  const active = sortOnServer ? ranked : saved;
  const addMutation = useAddWatchlistItem(id);
  const removeMutation = useRemoveWatchlistItem(id);
  const reorderMutation = useReorderWatchlistItems(id);
  // One change at a time, so a reorder never races a removal.
  const busy = addMutation.isPending || removeMutation.isPending || reorderMutation.isPending;
  const [query, setQuery] = useState('');
  const [editing, setEditing] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const items = watchlist?.items ?? [];
  const assetIds = items.map((item) => item.asset_id);
  const shown = active.data;
  const searching = query.trim().length > 0;
  // Items on pages that are not loaded still count as added.
  const allItems = useWatchlistItems(id, searching && saved.hasNextPage);
  const savedIds = allItems.data ? allItems.data.map((item) => item.asset_id) : assetIds;
  const { hasNextPage, isFetching, isFetchNextPageError, fetchNextPage } = active;
  const emptiedPage = shown?.items.length === 0 && hasNextPage;

  // Every loaded item was removed, so there is nothing left to scroll.
  useEffect(() => {
    if (emptiedPage && !isFetching && !isFetchNextPageError) fetchNextPage();
  }, [emptiedPage, isFetching, isFetchNextPageError, fetchNextPage]);

  function changeSort(mode: WatchlistSort) {
    setSort(mode);
    // With every item loaded the app can sort by itself. Otherwise the backend
    // sorts, so the ranking covers items on later pages.
    setSortOnServer(mode === 'daily_change' && saved.hasNextPage);
  }

  async function run(action: () => Promise<unknown>, failure: string) {
    if (busy) return;
    setActionError(null);
    try {
      await action();
    } catch (err) {
      setActionError(`${failure}: ${errorMessage(err)}`);
    }
  }

  function add(asset: Asset) {
    run(() => addMutation.mutateAsync(asset.id), `Could not add ${asset.symbol}`);
  }

  function remove(item: WatchlistItemView) {
    run(() => removeMutation.mutateAsync(item.asset_id), `Could not remove ${item.symbol}`);
  }

  function move(from: number, to: number) {
    if (to < 0 || to >= assetIds.length) return undefined;
    return () => {
      const order = [...assetIds];
      [order[from], order[to]] = [order[to], order[from]];
      run(() => reorderMutation.mutateAsync(order), 'Could not save the new order');
    };
  }

  function toggleEditing() {
    // Reordering only makes sense in the saved order.
    changeSort('saved');
    setEditing(!editing);
  }

  function search(value: string) {
    if (value.trim()) changeSort('saved');
    setQuery(value);
    setEditing(false);
    setActionError(null);
  }

  return (
    <Screen>
      <Header
        showBack
        title={watchlist?.name ?? 'Watchlist'}
        subtitle={watchlist ? countLabel(watchlist.total, 'asset') : undefined}
      >
        {watchlist && <SearchInput value={query} onChange={search} />}
      </Header>
      {isPending && <LoadingState message="Loading watchlist…" />}
      {error && !watchlist && (
        <ErrorState title="Could not load this watchlist" message={errorMessage(error)} onRetry={() => refetch()} />
      )}
      {watchlist && (
        <Column className="flex-1">
          {actionError && (
            <View className="px-5 pt-5">
              <ErrorBanner message={actionError} onDismiss={() => setActionError(null)} />
            </View>
          )}
          {active.error && shown && !isFetchNextPageError && (
            <View accessibilityRole="alert" className="mx-5 mt-5 gap-3 rounded-xl bg-red-50 p-4">
              <Text className="text-sm text-red-800">Could not refresh this watchlist: {errorMessage(active.error)}</Text>
              <Button label="Try again" variant="danger" onPress={() => active.refetch()} />
            </View>
          )}
          {searching ? (
            <SearchResults
              query={query}
              savedIds={savedIds}
              addingId={addMutation.isPending ? addMutation.variables : null}
              disabled={busy}
              onAdd={add}
              onDone={() => search('')}
            />
          ) : (
            <FlatList
              data={sortWatchlistItems(shown?.items ?? [], sort)}
              extraData={[editing, busy, sort]}
              keyExtractor={(item) => item.asset_id}
              contentContainerClassName="gap-3 p-5 pb-10"
              ListHeaderComponent={
                watchlist.total > 0 ? (
                  <View className="gap-3">
                    {shown && shown.missingCount > 0 && (
                      <PartialDataBanner
                        title={`Missing data for ${shown.missingCount} of ${countLabel(shown.items.length, hasNextPage ? 'loaded asset' : 'asset')}`}
                        message="Your assets are all here. Each marked asset says what is missing."
                        retrying={isFetching}
                        onRetry={shown.canRetry ? () => active.refetch() : undefined}
                      />
                    )}
                    <View className="flex-row items-center justify-between gap-3">
                      {editing ? (
                        <Text className="flex-1 text-base font-semibold text-slate-800">Reorder or remove</Text>
                      ) : (
                        <SortToggle value={sort} onChange={changeSort} />
                      )}
                      <Button
                        label={editing ? 'Done' : 'Edit'}
                        icon={editing ? Check : Pencil}
                        variant={editing ? 'primary' : 'secondary'}
                        onPress={toggleEditing}
                      />
                    </View>
                    {sort === 'daily_change' && (
                      <Text className="text-xs text-slate-500">
                        Highest daily change first. Assets without one are at the bottom.
                      </Text>
                    )}
                  </View>
                ) : undefined
              }
              ListEmptyComponent={
                shown && !hasNextPage ? (
                  <EmptyState title="This watchlist is empty" message="Search above to add your first stock or coin." />
                ) : active.error && !shown ? (
                  <ErrorState
                    title="Could not sort this watchlist"
                    message={errorMessage(active.error)}
                    onRetry={() => active.refetch()}
                  />
                ) : isFetchNextPageError ? undefined : (
                  <LoadingState message={sortOnServer ? 'Sorting by daily change…' : 'Loading assets…'} />
                )
              }
              onEndReachedThreshold={0.5}
              onEndReached={() => {
                if (hasNextPage && !isFetching && !isFetchNextPageError && !busy) fetchNextPage();
              }}
              ListFooterComponent={
                <LoadMoreFooter
                  loading={active.isFetchingNextPage && !emptiedPage}
                  failed={isFetchNextPageError}
                  noun="assets"
                  onRetry={() => fetchNextPage()}
                />
              }
              renderItem={({ item, index }) => (
                <WatchlistItemCard
                  item={item}
                  edit={
                    editing
                      ? {
                          disabled: busy,
                          onMoveUp: move(index, index - 1),
                          onMoveDown: move(index, index + 1),
                          onRemove: () => remove(item),
                        }
                      : undefined
                  }
                />
              )}
            />
          )}
        </Column>
      )}
    </Screen>
  );
}
