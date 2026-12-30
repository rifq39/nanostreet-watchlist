import { useEffect, useState } from 'react';
import { FlatList, Text, View } from 'react-native';
import type { Asset } from '../../business/models';
import { useSearchAssets } from '../../business/useCases/searchAssetsUseCase';
import { mapProviderError } from '../../data/mappers';
import { errorMessage } from '../format';
import { Button } from './Button';
import { EmptyState } from './EmptyState';
import { ErrorState } from './ErrorState';
import { LoadingState } from './LoadingState';
import { LoadMoreFooter } from './LoadMoreFooter';
import { PartialDataBanner } from './PartialDataBanner';
import { SearchResultRow } from './SearchResultRow';

const DEBOUNCE_MS = 400;

type SearchResultsProps = {
  query: string;
  savedIds: string[];
  addingId: string | null;
  disabled: boolean;
  onAdd: (asset: Asset) => void;
  onDone: () => void;
};

export function SearchResults({ query, savedIds, addingId, disabled, onAdd, onDone }: SearchResultsProps) {
  const typed = query.trim();
  const [settled, setSettled] = useState(typed);
  const { data, error, refetch, isFetching, hasNextPage, fetchNextPage, isFetchingNextPage, isFetchNextPageError } =
    useSearchAssets(settled);

  // Wait until typing pauses before calling the backend.
  useEffect(() => {
    const timer = setTimeout(() => setSettled(typed), DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [typed]);

  const waiting = typed !== settled;
  const warnings = data?.provider_errors.map(mapProviderError) ?? [];

  return (
    <View className="flex-1">
      <View className="flex-row items-center justify-between px-5 pt-4">
        <Text className="text-base font-semibold text-slate-800">Search results</Text>
        <Button label="Done" variant="secondary" onPress={onDone} />
      </View>
      {waiting || (!data && !error) ? (
        <LoadingState message="Searching…" />
      ) : !data ? (
        <ErrorState title="Could not search" message={errorMessage(error)} onRetry={() => refetch()} />
      ) : (
        <FlatList
          data={data.results}
          keyExtractor={(asset) => asset.id}
          keyboardShouldPersistTaps="handled"
          keyboardDismissMode="on-drag"
          contentContainerClassName="gap-3 p-5 pb-10"
          ListHeaderComponent={
            warnings.length > 0 ? (
              <PartialDataBanner
                title="Some results may be missing"
                message={warnings.join('\n')}
                retrying={isFetching && !isFetchingNextPage}
                onRetry={() => refetch()}
              />
            ) : undefined
          }
          ListEmptyComponent={
            warnings.length > 0 ? undefined : (
              <EmptyState title="No results" message={`Nothing matched "${typed}". Try another symbol or name.`} />
            )
          }
          onEndReachedThreshold={0.5}
          onEndReached={() => {
            if (hasNextPage && !isFetching && !isFetchNextPageError) fetchNextPage();
          }}
          ListFooterComponent={
            <LoadMoreFooter
              loading={isFetchingNextPage}
              failed={isFetchNextPageError}
              noun="results"
              onRetry={() => fetchNextPage()}
            />
          }
          renderItem={({ item }) => (
            <SearchResultRow
              asset={item}
              added={savedIds.includes(item.id)}
              adding={addingId === item.id}
              disabled={disabled}
              onAdd={() => onAdd(item)}
            />
          )}
        />
      )}
    </View>
  );
}
